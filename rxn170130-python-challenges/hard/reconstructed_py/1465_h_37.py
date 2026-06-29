# Decompiled with PyLingual (https://pylingual.io)
# Internal filename: C:\Users\jvict\Documents\Python Scripts\Sims 4 Python Script Workspace\My Script Mods\DirectControls\Scripts\victorandrade_dc\main.py
# Bytecode version: 3.7.0 (3394)
# Source timestamp: 2019-06-27 15:28:22 UTC (1561649302)

global dc_active
global has_seen_welcome_msg
global first_person
global target_location
global is_moving
global is_traversing_portal
global has_go_here
global sprinting
global move_input_x_ticks
global is_canceled_ticks
global move_input_y_ticks
global camera_forward
global dc_routing_ticks
global move_input
global has_go_here_ticks
import victorandrade_dc.injector as injector
import services
import services.terrain_service
import victorandrade_dc.camera as dc_camera
import camera
import sims4.commands
import sims4.math
import sims4.resources
import victorandrade_dc.routing as dc_routing
import routing
import clock
import element_utils
import animation.asm
from zone import Zone
from server.client import Client
from server_commands.sim_commands import CommandTuning
from elements import RepeatElement, GeneratorElement
from _math import Transform, Vector3, Vector2, Quaternion
from .math_utils import quaternion_lerp, vector3_lerp
from .portals import portal_in_range_traverse_location, get_all_portals
from .interaction import add_settings_interaction, remove_settings_interaction
from .menu import show_ok_dialog
from .settings import save_instances_into_settings, write_settings
from audio.primitive import PlaySound
from animation.animation_element import animate_states
from animation.animation_utils import flush_all_animations
from objects.object_enums import ResetReason
from objects.components.types import ROUTING_COMPONENT
from interactions.context import QueueInsertStrategy, InteractionContext
from interactions.interaction_finisher import FinishingType
from interactions.base.super_interaction import LifetimeState
from interactions.priority import Priority
from distributor.distributor_service import DistributorService
from objects import VisibilityState
SA_DIRECTCONTROL = 10641075222290490629
dc_active = False
dc_routing_ticks = 0
dc_routing_ticks_timeout = 0
first_person = False
sprinting = False
move_input = Vector2(0.0, 0.0)
mouse_move = 0.0
target_location = None
camera_forward = Vector3(0.0, 0.0, 0.0)
is_moving = False
is_traversing_portal = False
movement_smoothness = 2.0
rotation_smoothness = 5.0
first_person_smoothness = 10
move_input_x_ticks = 0
move_input_y_ticks = 0
move_input_ticks_timeout = 5
walk_distance = 0.08
run_distance = 0.2
has_go_here = False
has_go_here_ticks = 0
has_go_here_ticks_timeout = 60
is_canceled_ticks = 0
ghost_mode = False
can_go_through_portals = True
sim_auto_interaction = True
camera_lock = True
has_seen_welcome_msg = False

@sims4.commands.Command('dc', 'directcontrols', command_type=sims4.commands.CommandType.Live)
def dc_toggle(_connection=None):
    global dc_active
    dc_active = not dc_active
    output = sims4.commands.CheatOutput(_connection)
    active_sim = services.client_manager().get_first_client().active_sim
    if dc_active:
        output('Direct Controls are now enabled.')
        sound = PlaySound(None, 10013957279078204998)
        camera.focus_on_sim(active_sim)
    else:
        output('Direct Controls are now disabled.')
        sound = PlaySound(None, 4319851540372604650)
    sound.start()
    return dc_active

@sims4.commands.Command('dc.firstperson', command_type=sims4.commands.CommandType.Live)
def dc_first_person(value: bool=False, _connection=None):
    global first_person
    output = sims4.commands.CheatOutput(_connection)
    active_sim = services.client_manager().get_first_client().active_sim
    if not first_person and value:
        output('Direct Controls are now in first person mode.')
        sound = PlaySound(None, 10013957279078204998)
        sound.start()
    elif first_person and (not value):
        output('Direct Controls are now in normal mode.')
        active_sim.opacity = 1.0
        sound = PlaySound(None, 4319851540372604650)
        sound.start()
    first_person = value

@injector.inject_to(Zone, 'on_loading_screen_animation_finished')
def dc_on_zone_load(original, self):
    global has_seen_welcome_msg
    original(self)
    get_all_portals()
    if not has_seen_welcome_msg:
        show_ok_dialog(title=4271438888, text=4271438889)
        has_seen_welcome_msg = True
        save_instances_into_settings()
        write_settings()
    client = services.client_manager().get_first_client()
    if client is not None and sim_auto_interaction:
        active_sim = client.active_sim
        add_settings_interaction(active_sim)

@injector.inject_to(Client, 'set_active_sim_info')
def dc_set_active_sim_info(original, self, sim_info):
    active_sim = services.client_manager().get_first_client().active_sim
    if active_sim is not None:
        affordance = services.affordance_manager().get(SA_DIRECTCONTROL)
        for si in active_sim.si_state:
            if si.affordance is affordance:
                si.cancel(FinishingType.USER_CANCEL, 'Stop Moving')
        remove_settings_interaction(active_sim)
    original(self, sim_info)
    if sim_info is not None and sim_auto_interaction:
        add_settings_interaction(sim_info.get_sim_instance())

@injector.inject_to(Zone, 'update')
def dc_zone_update(original, self, absolute_ticks):
    original(self, absolute_ticks)
    sims4.commands.execute('dc.tick', None)

@sims4.commands.Command('dc.tick', command_type=sims4.commands.CommandType.Live)
def dc_tick(_connection=None):
    global has_go_here_ticks
    global is_canceled_ticks
    global dc_routing_ticks
    global camera_forward
    global move_input_y_ticks
    global move_input_x_ticks
    global has_go_here
    global is_traversing_portal
    global target_location
    output = sims4.commands.CheatOutput(_connection)
    client = services.client_manager().get_first_client()
    timeline = services.time_service().sim_timeline
    zone = services.current_zone()
    game_clock = services.game_clock_service()
    if client is None:
        return
    active_sim = client.active_sim
    if active_sim is None:
        return

    def start_moving():
        global is_moving
        is_moving = True
        affordance_manager = services.affordance_manager()
        if not has_dc_interaction():
            context = InteractionContext(active_sim, InteractionContext.SOURCE_SCRIPT_WITH_USER_INTENT, Priority.High, insert_strategy=QueueInsertStrategy.FIRST)
            active_sim.push_super_affordance(affordance_manager.get(SA_DIRECTCONTROL), active_sim, context)

    def stop_moving():
        global target_location
        global camera_forward
        global is_moving
        is_moving = False
        camera_forward = Vector3(0.0, 0.0, 0.0)
        target_location = None
        cancel_dc_interaction()
        active_sim.opacity = 1.0
        if not ghost_mode:
            timeline.schedule(element_utils.build_element(_validate_sim))
        timeline.schedule(element_utils.build_element(flush_all_animations))

    def can_move():
        routing_component = active_sim.get_component(ROUTING_COMPONENT)
        return active_sim.posture.unconstrained and active_sim.location.routing_surface.type != routing.SurfaceType.SURFACETYPE_OBJECT and (active_sim.location.routing_surface.type != routing.SurfaceType.SURFACETYPE_POOL) and (game_clock.clock_speed == clock.ClockSpeedMode.NORMAL) and (not has_go_here_interaction()) and (routing_component.current_path is None) and (routing_component.route_interaction is None)

    def _validate_sim(_):
        active_sim.validate_current_location_or_fgl(from_reset=True)

    def has_go_here_interaction():
        global has_go_here_ticks
        global has_go_here
        affordance = services.affordance_manager().get(14410)
        for si in active_sim.get_all_running_and_queued_interactions():
            if si.affordance is affordance:
                has_go_here = True
                has_go_here_ticks = 0
                return True
        return has_go_here

    def has_dc_interaction():
        affordance = services.affordance_manager().get(SA_DIRECTCONTROL)
        for si in active_sim.get_all_running_and_queued_interactions():
            if si.affordance is affordance:
                return True
        return False

    def get_running_dc_interaction():
        affordance = services.affordance_manager().get(SA_DIRECTCONTROL)
        for si in active_sim.get_all_running_and_queued_interactions():
            if si.affordance is affordance and si._lifetime_state == LifetimeState.RUNNING:
                return si
        return None

    def get_canceled_dc_interaction():
        affordance = services.affordance_manager().get(SA_DIRECTCONTROL)
        for si in active_sim.get_all_running_and_queued_interactions():
            if si.affordance is affordance and si._lifetime_state == LifetimeState.CANCELED:
                return si
        return None

    def cancel_dc_interaction():
        affordance = services.affordance_manager().get(SA_DIRECTCONTROL)
        for si in active_sim.si_state:
            if si.affordance is affordance and si._lifetime_state == LifetimeState.RUNNING:
                si.cancel(FinishingType.USER_CANCEL, 'Stop Moving')
    si = get_running_dc_interaction()
    if dc_active:
        if not is_moving and si is not None:
            stop_moving()
        if dc_routing_ticks > dc_routing_ticks_timeout:
            dc_routing_ticks = 0
            if move_input.x != 0.0 or move_input.y != 0.0:
                if can_move():
                    if si is not None:
                        if camera_forward.x == 0.0 and camera_forward.y == 0.0 and (camera_forward.z == 0.0):
                            camera_forward = active_sim.position - camera._camera_position
                        if target_location is None:
                            target_location = routing.Location(active_sim.position, active_sim.orientation, active_sim.location.routing_surface)
                        camera_direction = camera_forward
                        camera_direction.y = 0.0
                        camera_direction = sims4.math.vector_normalize(camera_direction)
                        camera_position = active_sim.position - camera_forward
                        if not first_person:
                            if camera_lock:
                                camera.focus_on_sim(active_sim)
                            active_sim.opacity = 1.0
                        else:
                            camera.focus_on_sim(active_sim)
                            active_sim.opacity = 0.0001
                        camera_right = sims4.math.vector_cross(Vector3(0.0, 1.0, 0.0), camera_direction)
                        camera_right.y = 0.0
                        camera_right = sims4.math.vector_normalize(camera_right)
                        sim_forward = active_sim.forward
                        sim_right = sims4.math.vector_cross(Vector3(0.0, 1.0, 0.0), sim_forward)
                        sim_right.y = 0.0
                        sim_right = sims4.math.vector_normalize(sim_right)
                        target_direction = move_input.y * camera_direction + move_input.x * camera_right if not first_person else move_input.y * sim_forward + move_input.x * sim_right
                        target_direction = sims4.math.vector_normalize(target_direction)
                        move_distance = walk_distance if not sprinting else run_distance
                        if active_sim.sim_info.is_toddler:
                            move_distance *= 0.25
                        target_orientation = sims4.math.angle_to_yaw_quaternion(sims4.math.vector3_angle(target_direction))
                        if first_person and move_input.y == -1.0:
                            sim_orientation = active_sim.orientation
                            sim_position = target_location.position + target_direction * move_distance
                        else:
                            orientation_smoothness = rotation_smoothness if not first_person else first_person_smoothness
                            if first_person and move_input.y != 1.0 and (move_input.x != 0.0):
                                orientation_smoothness *= 2.5
                                sim_position = target_location.position
                            else:
                                sim_position = target_location.position + active_sim.forward * move_distance
                            sim_orientation = quaternion_lerp(active_sim.orientation, target_orientation, 1.0 / orientation_smoothness)
                        sim_position.y = services.terrain_service.terrain_object().get_routing_surface_height_at(sim_position.x, sim_position.z, active_sim.location.routing_surface)
                        target_transform = Transform(vector3_lerp(active_sim.position, sim_position, 1.0 / movement_smoothness), sim_orientation)
                        target_location = routing.Location(sim_position, sim_orientation, active_sim.location.routing_surface)
                        portal_traverse_location = portal_in_range_traverse_location(active_sim, sim_position.x, sim_position.y, sim_position.z)
                        if portal_traverse_location is not None and (not is_traversing_portal) and can_go_through_portals:
                            dc_camera.focus_on_location(portal_traverse_location)
                            dc_routing.go_here(active_sim, portal_traverse_location)
                            is_traversing_portal = True
                        elif portal_traverse_location is None:
                            is_traversing_portal = False
                        if active_sim.validate_location(target_location):
                            active_sim.transform = target_transform
                            si.collide(False)
                            if ghost_mode and (not first_person):
                                active_sim.opacity = 1.0
                        elif ghost_mode:
                            if not first_person:
                                active_sim.opacity = 0.5
                            active_sim.transform = target_transform
                            si.collide(False)
                        else:
                            active_sim.transform = Transform(active_sim.position, sim_orientation)
                            target_location = routing.Location(active_sim.position, active_sim.orientation, active_sim.location.routing_surface)
                            si.collide()
                elif not is_moving:
                    start_moving()
                if is_moving:
                    stop_moving()
            if si is not None:
                if sprinting and (not si.sprinting):
                    si.sprint()
                if not sprinting and si.sprinting:
                    si.walk()
        else:
            dc_routing_ticks += 1
    elif si is not None:
        stop_moving()
    if move_input.y != 0.0:
        move_input_y_ticks += 1
        if move_input_y_ticks > move_input_ticks_timeout:
            move_input.y = 0.0
            move_input_y_ticks = 0
    if move_input.x != 0.0:
        move_input_x_ticks += 1
        if move_input_x_ticks > move_input_ticks_timeout:
            move_input.x = 0.0
            move_input_x_ticks = 0
    if has_go_here:
        has_go_here_ticks += 1
        if has_go_here_ticks > has_go_here_ticks_timeout:
            has_go_here = False
            has_go_here_ticks = 0
    if get_canceled_dc_interaction() is not None:
        is_canceled_ticks += 1
        if is_canceled_ticks > 50:
            active_sim.reset(ResetReason.RESET_EXPECTED, None, 'Force Cancel DCInteraction')
            is_canceled_ticks = 0
    else:
        is_canceled_ticks = 0

@sims4.commands.Command('dc.moveforward', command_type=sims4.commands.CommandType.Live)
def dc_moveforward(_connection=None):
    global move_input_y_ticks
    move_input.y = 1.0
    move_input_y_ticks = 0

@sims4.commands.Command('dc.movebackwards', command_type=sims4.commands.CommandType.Live)
def dc_movebackwards(_connection=None):
    global move_input_y_ticks
    move_input.y = -1.0
    move_input_y_ticks = 0

@sims4.commands.Command('dc.moveleft', command_type=sims4.commands.CommandType.Live)
def dc_moveleft(_connection=None):
    global move_input_x_ticks
    move_input.x = 1.0
    move_input_x_ticks = 0

@sims4.commands.Command('dc.moveright', command_type=sims4.commands.CommandType.Live)
def dc_moveright(_connection=None):
    global move_input_x_ticks
    move_input.x = -1.0
    move_input_x_ticks = 0

@sims4.commands.Command('dc.sprint', command_type=sims4.commands.CommandType.Live)
def dc_sprint(value: bool=False, _connection=None):
    global sprinting
    sprinting = value

@sims4.commands.Command('dc.iscameralocked', command_type=sims4.commands.CommandType.Live)
def dc_is_camera_locked(_connection=None):
    return camera_lock