from __future__ import annotations
import asyncio
import re
import nodriver
from loguru import logger
from xilriws.constants import ACCESS_URL
from xilriws.debug import IS_DEBUG
from xilriws.extension_comm import FINISH_PROXY, FINISH_COOKIE_PURGE
from xilriws.ptc_auth import LoginException
from xilriws.reese_cookie import ReeseCookie
from browser import Browser, ProxyException
from xilriws.ptc import ptc_utils

logger = logger.bind(name="Browser")

class BrowserAuth(Browser):
    consecutive_failures: int = 0

    async def get_reese_cookie(self) -> ReeseCookie | None:
        try:
            # Start browser
            await self.start_browser()

            # Setup JS check handler
            js_future, js_check_handler = await self.get_js_check_handler(ACCESS_URL)

            # Add listener for cookie purge
            cookie_future = await self.ext_comm.add_listener(FINISH_COOKIE_PURGE)

            # Open a new tab
            await self.new_tab()

            # Change proxy if needed
            await self.change_proxy()

            # Restore cookies if available
            if self.last_cookies:
                if cookie_future and not cookie_future.done():
                    try:
                        await asyncio.wait_for(cookie_future, timeout=2)
                    except asyncio.TimeoutError:
                        logger.info("Didn't get confirmation that cookies were cleared, continuing anyway")

                await self.browser.cookies.set_all(self.last_cookies)

            # Log IP in debug mode
            if IS_DEBUG:
                await self.log_ip()

            # Set up response handler
            self.tab.add_handler(
                nodriver.cdp.network.ResponseReceived, js_check_handler
            )

            logger.info("Opening PTC")
            await self.tab.get(url=f"{ACCESS_URL}login")

            # Handle potential errors
            html = await self.tab.get_content()
            if "neterror" in html.lower():
                proxy = self.proxies.current_proxy
                proxy.invalidate()
                raise ProxyException(f"Page couldn't be reached (Proxy: {proxy.url})")

            imp_code, imp_reason = ptc_utils.get_imperva_error_code(html)
            if imp_code not in ('15', '?'):
                proxy.invalidate()
                raise LoginException(
                    f"Error code {imp_code} ({imp_reason}) with Proxy ({proxy.url})"
                )
            
            logger.info("Successfully got error 15 page")
            if not js_future.done():
                try:
                    await asyncio.wait_for(js_future, timeout=10)
                except asyncio.TimeoutError:
                    raise LoginException("Timeout on JS challenge")

                self.tab.handlers.clear()
                logger.info("JS check done. Reloading")
                await self.tab.reload()

            new_html = await self.tab.get_content()
            if "log in" not in new_html.lower():
                logger.debug(new_html)
                proxy.rate_limited()
                imp_code, imp_reason = ptc_utils.get_imperva_error_code(html)
                raise LoginException(
                    f"Didn't pass JS check. Code {imp_code} ({imp_reason})"
                )
            
            logger.info("Getting cookies from browser")
            all_cookies = await self.get_cookies()

            self.consecutive_failures = 0
            return ReeseCookie(all_cookies, proxy.full_url.geturl())

        except LoginException as e:
            logger.error(f"{e} while getting cookie")
            self.consecutive_failures += 1
            return None

        except ProxyException as e:
            logger.error(f"{e} while getting cookie")
            return None

        except Exception as e:
            logger.exception("Exception in browser", e)
            logger.error(
                "Error while getting cookie from browser, it will be restarted next time"
            )
            self.consecutive_failures += 1
            await self.stop_browser()
            return None
