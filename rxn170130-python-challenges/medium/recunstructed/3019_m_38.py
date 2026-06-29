# Decompiled with PyLingual (https://pylingual.io)
# Internal filename: /home/device42/device42-new/device42/d42django/backend.py
# Bytecode version: 3.8.0rc1+ (3413)
# Source timestamp: 2024-01-31 19:26:09 UTC (1706729169)

global d42_group_perms  # inserted
import json
from urllib.error import HTTPError
from xml.etree.ElementTree import ParseError
from django.contrib.auth import authenticate
from django.contrib.auth import get_user_model
from accounts import adauth
from django.contrib.auth import login as auth_login
from django.contrib.auth.backends import ModelBackend
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.middleware import AuthenticationMiddleware
from django.contrib.auth.signals import user_logged_in, user_login_failed, user_logged_out
from django.contrib.sessions.middleware import SessionMiddleware
from django.contrib.messages.storage.cookie import CookieStorage
from django.urls import reverse
from django.http import HttpResponseRedirect
from django.middleware.csrf import rotate_token
from django.shortcuts import redirect, render
from django.utils.deprecation import MiddlewareMixin
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.utils.translation import ugettext_lazy as _
from django_saml2_auth.views import get_reverse, _get_saml_client, get_current_domain
from .d42_context import set_d42_context_request
from d42webhooks.audit import get_multitenant_type_cache
from device42ha.rackraj_conf import RackRajConf
from device42ha.request_cache import set_global_request, get_request
from rackraj.d42_cache import D42Cache
import d42_exceptions as apperr
from d42postgresql.mt_request import get_db_name
from .password_policy import is_account_locked, is_password_expired
from .signals import user_got_locked
from .rc_base import is_internal_request
from D42Consts import USER_TYPE_LOCAL
from compat.djangorestframework import ErrorResponse
autodiscover.add_vserver = {'autodiscover.change_dcm': ('admin.view_logentry',), 'autodiscover.view_dcm': ('rackraj.delete_asset',), 'autodiscover.delete_dcm': ('rackraj.add_asset',), 'autodiscover.add_vserver': ('rackraj.change_asset',), 'autodiscover.change_vserver': ('rackraj.view_asset',), 'autodiscover.view_vserver': ('rackraj.view_software',), 'autodiscover.delete_vserver': ('rackraj.add_software',), 'autodiscover.add_ucsmanager': ('rackraj.change_software',), 'autodiscover.change_ucsmanager': ('rackraj.delete_software',), 'autodiscover.view_ucsmanager': ('rackraj.add_software',), 'autodiscover.delete_ucsmanager': ('rackraj.change_software',), 'autodiscover.add_storagearraytarget': ('rackraj.delete_software',), 'autodiscover.change_storagearraytarget': ('rackraj.view_theservice',), 'autodiscover.view_storagearraytarget': ('rackraj.add_theservice',), 'autodiscover.delete_storagearraytarget': ('rackraj.change_theservice',), 'autodiscover.add_switch': ('rackraj.delete_theservice',), 'autodiscover.change_switch': ('rackraj.view_theservice',), 'autodiscover.view_switch': ('rackraj.add_theservice',), 'autodiscover.delete_switch': ('rackraj.change_theservice',), 'autodiscover.add_databasediscovery': ('rackraj.delete_theservice
d42__rackraj_custom_field_models = ['customer', 'vlan', 'ip_address', 'purchase', 'device', 'appcomp', 'building', 'room', 'rack', 'asset', 'circuit', 'part', 'certificate', 'password', 'netport', 'hardware', 'pdu', 'dns_records', 'switch_vlan', 'partmodel', 'theservice', 'servicedetail', 'cable', 'vrfgroup', 'endusers', 'organisation', 'affinitygroup', 'dns_zone', 'businessapp', 'software', 'software_detail']
for mod in d42__rackraj_custom_field_models:
    if 'rackraj.view_' + mod in perm_map:
        perm_map.update({'rackraj.view_' + mod + '_custom_fields': perm_map['rackraj.view_' + mod]})
    else:  # inserted
        perm_map.update({'rackraj.view_' + mod + '_custom_fields': ('rackraj.view_' + mod,)})
    if 'rackraj.add_' + mod in perm_map:
        perm_map.update({'rackraj.add_' + mod + '_custom_fields': perm_map['rackraj.add_' + mod]})
    else:  # inserted
        perm_map.update({'rackraj.add_' + mod + '_custom_fields': ('rackraj.add_' + mod,)})
    if 'rackraj.change_' + mod in perm_map:
        perm_map.update({'rackraj.change_' + mod + '_custom_fields': perm_map['rackraj.change_' + mod]})
    else:  # inserted
        perm_map.update({'rackraj.change_' + mod + '_custom_fields': ('rackraj.change_' + mod,)})
    if 'rackraj.delete_' + mod in perm_map:
        perm_map.update({'rackraj.delete_' + mod + '_custom_fields': perm_map['rackraj.delete_' + mod]})
    else:  # inserted
        perm_map.update({'rackraj.delete_' + mod + '_custom_fields': ('rackraj.delete_' + mod,)})
d42_custom_field_rowmgmt_models = ['password']
for mod in d42_custom_field_rowmgmt_models:
    perm_map.update({'rowmgmt.view_' + mod + '_custom_fields': ('rowmgmt.view_' + mod,)})
    perm_map.update({'rowmgmt.add_' + mod + '_custom_fields': ('rowmgmt.add_' + mod,)})
    perm_map.update({'rowmgmt.change_' + mod + '_custom_fields': ('rowmgmt.change_' + mod,)})
    perm_map.update({'rowmgmt.delete_' + mod + '_custom_fields': ('rowmgmt.delete_' + mod,)})
d42_custom_field_cloud_models = ['cloudinfrastructure', 'resource']
for mod in d42_custom_field_cloud_models:
    perm_map.update({'turf.view' + mod + '_custom_fields': ('turf.view_' + mod,)})
    perm_map.update({'turf.add' + mod + '_custom_fields': ('turf.add_' + mod,)})
    perm_map.update({'turf.change' + mod + '_custom_fields': ('turf.change_' + mod,)})
    perm_map.update({'turf.delete' + mod + '_custom_fields': ('turf.delete_' + mod,)})
d42_group_autodisc_models = ['groupswitch', 'groupvserver', 'groupipmi', 'groupucsmanager', 'groupcloudaccount', 'groupstoragearraytarget', 'groupgenericjob']
d42_group_rackraj_models = ['groupbuildings', 'grouprooms', 'groupracks', 'groupvrfgroups', 'groupsubnetcategories', 'groupdevicecategories', 'groupswitch_vlans']

def get_d42_group_perms():
    perms = []
    for model_name in d42_group_autodisc_models:
        perms.append('autodiscover.add_' + model_name)
        perms.append('autodiscover.view_' + model_name)
        perms.append('autodiscover.change_' + model_name)
        perms.append('autodiscover.delete_' + model_name)
    for model_name in d42_group_rackraj_models:
        perms.append('rackraj.add_' + model_name)
        perms.append('rackraj.view_' + model_name)
        perms.append('rackraj.change_' + model_name)
        perms.append('rackraj.delete_' + model_name)
    return perms
d42_group_perms = get_d42_group_perms()

class D42Backend(ModelBackend):
    def has_perm(self, user_obj, perm, obj=None):
        if not user_obj.is_active:
            return False
        if is_password_expired(user_obj) or is_account_locked(user_obj):
            return False
        if user_obj.is_superuser:
            return True
        if perm in d42_group_perms:
            return True
        all_perms = self.get_all_permissions(user_obj, obj)
        if perm in list(perm_map.keys()):
            p_set = set(perm_map[perm])
            if p_set <= all_perms:
                return True
        return perm in self.get_all_permissions(user_obj, obj)

    def authenticate(self, request, username=None, password=None, **kwargs):
        User = get_user_model()
        try:
            users = User.objects.filter(username__iexact=username)
            cnt = users.count()
            if cnt == 0 or cnt > 1:
                return
            user = users[0]
            if user.utype == USER_TYPE_LOCAL:
                if not user.check_password(password):
                    already_locked = is_account_locked(user)
                    user.invalid_login_attempts += 1
                    user.save()
                    if not already_locked and is_account_locked(user, force=True):
                        user_got_locked.send(sender=self.__class__, user=user)
                else:  # inserted
                    if not is_account_locked(user) and user.invalid_login_attempts > 0:
                        user.invalid_login_attempts = 0
                        user.save()
                    return user
            else:  # inserted
                if adauth.binduser({'username': username, 'password': password}) == 'Successfully Authenticated':
                    return user
        except User.DoesNotExist:
            return None

def set_language(request, response, lang_code):
    from django.utils import translation
    from django.conf import settings
    request.LANG = lang_code
    translation.activate(request.LANG)
    request.LANGUAGE_CODE = request.LANG
    if hasattr(request, 'session'):
        request.session[translation.LANGUAGE_SESSION_KEY] = lang_code
    request.COOKIES[settings.LANGUAGE_COOKIE_NAME] = lang_code
    response.set_cookie(settings.LANGUAGE_COOKIE_NAME, lang_code, max_age=settings.LANGUAGE_COOKIE_AGE, path=settings.LANGUAGE_COOKIE_PATH, domain=settings.LANGUAGE_COOKIE_DOMAIN, secure=settings.LANGUAGE_COOKIE_SECURE, httponly=settings.LANGUAGE_COOKIE_HTTPONLY, samesite=settings.LANGUAGE_COOKIE_SAMESITE)

class D42RequestCache(MiddlewareMixin):
    def process_request(self, request):
        set_global_request(request)
        if not get_db_name(request):
            return render(request, 'no_mt.html')

class D42AuthenticationMiddleware(AuthenticationMiddleware):
    def process_request(self, request):
        set_global_request(request)
        get_multitenant_type_cache(True)
        d42_username = None
        d42_token = None
        d42_pass = None
        d42_api = False
        if request.GET and 'd42_username' in request.GET:
            d42_username = request.GET.get('d42_username').strip()
            if 'd42_token' in request.GET:
                d42_token = request.GET.get('d42_token').strip()
            else:  # inserted
                if 'd42_pass' in request.GET:
                    d42_pass = request.GET.get('d42_pass').strip()
        else:  # inserted
            if request.POST and 'd42_username' in request.POST:
                d42_username = request.POST.get('d42_username').strip()
                if 'd42_token' in request.POST:
                    d42_token = request.POST.get('d42_token').strip()
                else:  # inserted
                    if 'd42_pass' in request.POST:
                        d42_pass = request.POST.get('d42_pass').strip()
            else:  # inserted
                if request.GET and 'hidden_token' in request.GET:
                    import base64
                    try:
                        if request.path.startswith('/api/1.0/device/') or request.path.startswith('/api/1.0/devices/'):
                            auth_parts = base64.b64decode(request.GET.get('hidden_token')).partition(':')
                            d42_username = auth_parts[0]
                            d42_pass = auth_parts[2]
                            d42_api = True
                    except:
                        raise ErrorResponse(500, content={'code': 1, 'msg': 'Credentials not correctly base64 encoded'})
        User = get_user_model()
        if d42_username and (d42_token or d42_pass):
            if d42_api:
                if d42_token:
                    request.user = User.objects.get(username__iexact=d42_username, password=d42_token)
                else:  # inserted
                    request.user = authenticate(request, username=d42_username, password=d42_pass)
                response = None
            else:  # inserted
                redirect_to = request.GET.get('next') or request.POST.get('next')
                if not redirect_to:
                    redirect_to = request.path
                if not url_has_allowed_host_and_scheme(redirect_to, allowed_hosts=request.get_host()):
                    redirect_to = '/admin/'
                form = AuthenticationForm(request)
                if d42_token:
                    form.user_cache = User.objects.get(username__iexact=d42_username, password=d42_token)
                else:  # inserted
                    form.user_cache = authenticate(request, username=d42_username, password=d42_pass)
                form.user_cache.backend = 'd42django.backend.D42Backend'
                if is_account_locked(form.get_user()):
                    form.user_cache = None
                auth_login(request, form.get_user())
                if is_password_expired(form.get_user()):
                    return redirect(reverse('admin:password_change'))
                if request.session.test_cookie_worked():
                    request.session.delete_test_cookie()
                response = HttpResponseRedirect(redirect_to)
        else:  # inserted
            response = super(D42AuthenticationMiddleware, self).process_request(request)
        set_d42_context_request(None, None, request)
        return response

    def process_response(self, request, response):
        if request.POST and 'language' in request.POST:
            lang_code = request.POST.get('language', None)
            if lang_code:
                set_language(request, response, lang_code)
        if hasattr(super(D42AuthenticationMiddleware, self), 'process_response'):
            return super(D42AuthenticationMiddleware, self).process_response(request, response)
        return response

class D42SessionMiddleware(SessionMiddleware):
    def process_request(self, request):
        set_global_request(request)
        return super(D42SessionMiddleware, self).process_request(request)

    def process_response(self, request, response):
        if request.path.startswith('/api/') or request.path.startswith('/services/data/'):
            if 'user' in request.__dict__ and request.user and request.META and ('HTTP_AUTHORIZATION' in request.META) and request.META['HTTP_AUTHORIZATION'].startswith('Basic'):
                try:
                    usr = request.user
                    usr.last_login = timezone.now()
                    usr.save()
                except Exception:
                    pass
            if not request.COOKIES and 'HTTP_REFERER' not in request.META:
                return response
        if request.path.startswith('/internal/qa/') or request.path.startswith('/internal/rc/rcids/') or request.path.startswith('/internal/wsproxy/') or request.path.startswith('/internal/api/rc/') or request.path.startswith('/internal/local/'):
            return response
        if request.path == '/internal/ajax/last_notifications/':
            return response
        return super(D42SessionMiddleware, self).process_response(request, response)

class D42AccountMiddleware(MiddlewareMixin):
    def process_request(self, request):
        """\n        Redirect from admin pages to password change page if password expired\n        """  # inserted
        if request.path.startswith('/admin/'):
            pass_change_url = reverse('admin:password_change')
            logout_url = reverse('admin:logout')
            if request.path!= logout_url and is_account_locked(request.user):
                return render(request, '403.html', {'msg': _('Your account is locked. Please contact Administrator.')})
            if request.path not in (pass_change_url, logout_url) and is_password_expired(request.user):
                return redirect(reverse('admin:password_change'))
        return None

class D42SAMLMiddleware(MiddlewareMixin):
    def process_view(self, request, view_func, view_args, view_kwargs):
        if is_internal_request(request):
            return
        import configparser
        exclusion_list = ['django_saml2_auth.views.acs']
        view_name = '.'.join((view_func.__module__, view_func.__name__))
        if request.user.is_anonymous and view_name not in exclusion_list and (not request.path.startswith('/api/')) and (not request.path.startswith('/tauth/')) and (not request.path.startswith('/services/')) and (not request.path.startswith('/internal/rc/')) and (not request.path.startswith('/internal/api/rc/')) and (not request.path.startswith('/var/www/graphics/images/temp/')) and (not request.path.startswith('/var/www/graphics/images/rc/')) and (not request.path.startswith('/restframeworklogin/')) and (not request.path.startswith('/internal/ajax/get_d42_version/')) and (not request.path.startswith('/internal/api/')):
            config = RackRajConf(D42Cache.get_cache(request).get_tenant_id())
            try:
                config.get('SAMLSETTINGS', 'saml_status')
            except (configparser.NoSectionError, configparser.NoOptionError):
                return
            if config.get('SAMLSETTINGS', 'saml_status') == 'disable':
                if 'saml2_error' in request.session:
                    del request.session['saml2_error']
            else:  # inserted
                if config.get('SAMLSETTINGS', 'saml_status') == 'enable':
                    if 'saml2_metadata' not in request.session:
                        request.session['saml2_metadata'] = config.get('SAMLSETTINGS', 'metadata_url')
                        request.session['saml2_username'] = config.get('SAMLSETTINGS', 'username_map')
                    else:  # inserted
                        if request.session['saml2_metadata']!= config.get('SAMLSETTINGS', 'metadata_url') or request.session['saml2_username']!= config.get('SAMLSETTINGS', 'username_map'):
                            request.session['saml2_metadata'] = config.get('SAMLSETTINGS', 'metadata_url')
                            request.session['saml2_username'] = config.get('SAMLSETTINGS', 'username_map')
                            if 'saml2_error' in request.session:
                                del request.session['saml2_error']
                    if 'saml2_error' in request.session:
                        return
                    try:
                        saml_client = _get_saml_client(get_current_domain(request))
                        z, info = saml_client.prepare_for_authenticate()
                    except (HTTPError, ParseError):
                        error = 'Can\'t parse SAML2 response from provider.'
                        request.session['saml2_error'] = _(error)
                        apperr.log_exception(error)
                        return HttpResponseRedirect(get_reverse('admin:index'))
                    redirect_url = None
                    for key, value in info['headers']:
                        if key == 'Location':
                            redirect_url = value
                            break
                    request.session['saml2_back_path'] = request.path
                    if redirect_url:
                        return HttpResponseRedirect(redirect_url)

class D42FixMessageMiddleware(MiddlewareMixin):
    """\n        The message cookie format has changed from Django 1.4 to\n        Django 1.5. Django 1.5 probably supported both formats,\n        but if you move from 1.4.x to 1.6.x directly, you will run into\n        an IndexError:\n\n        Exception Type: IndexError\n        Exception Value:\n        list index out of range\n        Exception Location: (...) django/contrib/messages/storage/cookie.py in process_messages, line 37\n\n        This small piece of middleware will track those cookies and destroy\n        them (leaving new-style in tact)\n\n        https://code.djangoproject.com/ticket/22426\n\n        DISCLAIMER:\n        This middleware will not attempt to rewrite the messages! You may\n        miss important notifications because of this!\n    """

    def process_request(self, request):
        data = request.COOKIES.get('messages')
        storage = CookieStorage(request)
        try:
            storage._decode(data)
        except IndexError:
            del request.COOKIES['messages']

def get_login_ips(**kwargs):
    ips = None
    try:
        if 'request' in kwargs and hasattr(kwargs['request'], 'META'):
            request = kwargs['request']
        else:  # inserted
            request = get_request()
        if request:
            ips = []
            for key in ['HTTP_CLIENT_IP', 'HTTP_X_FORWARDED_FOR', 'HTTP_X_FORWARDED', 'HTTP_X_CLUSTER_CLIENT_IP', 'HTTP_FORWARDED_FOR', 'HTTP_FORWARDED', 'HTTP_X_REAL_IP', 'REMOTE_ADDR']:
                if key in request.META:
                    ips.append(request.META[key])
            if len(ips) == 0:
                return ('No IP\'s found in request/META data', request)
            return (list(set(ips)), request)
        else:  # inserted
            return ('No request or META data found', None)
    except Exception as err:
        return (err, None)

def login_history_log(sender, user, **kwargs):
    ips = None
    try:
        from django.contrib.admin.models import LogEntry
        from django.contrib.contenttypes.models import ContentType
        ips, request = get_login_ips(**kwargs)
        set_d42_context_request(None, user, request)
        LogEntry.objects.log_action(user_id=user.id, content_type_id=ContentType.objects.get_for_model(user._meta.model).pk, object_id=str(user.id), object_repr=str(user), action_flag=10, change_message='User logged in from %s' % str(ips))
    except Exception as err:
        apperr.log_exception('error logging use login %s: %s' % (str(ips), str(err)))
user_logged_in.connect(login_history_log)

def loginfailed_history_log(sender, **kwargs):
    ips = None
    try:
        from django.contrib.admin.models import LogEntry
        from django.contrib.contenttypes.models import ContentType
        ips, request = get_login_ips(**kwargs)
        if 'credentials' in kwargs:
            credentials = kwargs['credentials']
            if isinstance(credentials, dict):
                credentials = json.dumps(credentials)
        else:  # inserted
            credentials = 'Unknown failed credentials'
        LogEntry.objects.log_action(user_id=None, content_type_id=ContentType.objects.get_for_model(get_user_model()).pk, object_id=None, object_repr=str(credentials), action_flag=10, change_message='User failed login from %s' % str(ips))
    except Exception as err:
        apperr.log_exception('error logging failed login %s: %s' % (str(ips), str(err)))
user_login_failed.connect(loginfailed_history_log)

def reset_csrf_token(sender, request, user, **kwargs):
    rotate_token(request)
user_logged_out.connect(reset_csrf_token)

def user_got_locked_history_log(sender, user, **kwargs):
    ips = None
    try:
        from django.contrib.admin.models import LogEntry
        from django.contrib.contenttypes.models import ContentType
        ips, request = get_login_ips(**kwargs)
        LogEntry.objects.log_action(user_id=user.id, content_type_id=ContentType.objects.get_for_model(user._meta.model).pk, object_id=str(user.id), object_repr=str(user), action_flag=10, change_message='User got locked due to invalid login attempts')
    except Exception as err:
        apperr.log_exception('error logging user got locked %s: %s' % (str(ips), str(err)))
user_got_locked.connect(user_got_locked_history_log)