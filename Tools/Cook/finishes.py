"""Finish schedule for installed graphics, independent of texture residency.

Hardware is classified by use. Matching print art can be applied to a different
substrate outside. Never promote an unknown fixture to a glowing display.
"""
# 'lightbox' uses a signed-distance stencil only for the gate numerals.
# R/G also encode the coating on physical prints (see Terminal.metal).
GATE=('lightbox','32313A')
STAND=('lightbox','32A631')
WAY=('lightbox','786F74')
LETTERS=('lightbox','AE8470')
LCD=('sign','FFFFFF')
MEDIA=('sign','888888')
WASHI=('sign','666666')
# k=8. Material IDs for optical behaviour, never inferred from dark texels.
MONITOR=('sign','D1D1D1')
SLEEP=('sign','323232')
TOUCH=('sign','B4B4B4')
PAPER=('print','DDDDDD')
LAMINATE=('print','A89986')
ENAMEL=('print','695F60')
PAINT=('print','F8F8F8')

def group(keys):
    return frozenset(keys.split())

# References: pop0_00, pressp_1, phase4_5 (gate bank and inserts),
# daas01, daas02, pr26 (Canyon, check-in), station concourse photography.
_FIXED={
    WAY:group("""
        k_t1 k_depart k_station k_gates k_passport k_border k_back k_security k_arrive
        air_gates air_cross_in air_cross_out air_north air_south air_n air_s air_rail
        air_back air_main air_np air_sp air_down air_term air_mid air_tip
        dep_air dep_baggage dep_arrow arc_arr_left arc_arr_right arc_center
        arc_lift_left arc_lift_right arc_rail arr_curb_l arr_curb_r arr_dom arr_north
        arr_rail arr_south can_i can_exit st_t1 st_parking st_bridge st_exit st_cars st_bridge_back st_back st_ic st_info
        st_desk st_locker st_wifi st_hotel
    """),
    LETTERS:group("""
        air_gift air_market st_jr st_nankai st_jrdesk st_ticket st_ticket_nk st_nikko
        st_atm st_exchange
    """),
    ENAMEL:group("""
        k_shop k_cafe air_tea air_books air_duty air_parfum air_boarding
        air_card_lounge air_route_services air_clock arr_bags arr_delivery arr_exchange
        arr_mobile arr_level arr_clockN arr_clockS arc_gifts arc_tea arc_goods
        arc_sweets arc_craft arc_drink arc_coffee arc_drinks arc_north_2F arc_north_3F arc_south_2F arc_south_3F
        can_info can_level can_plaque dep_cart dep_lane dep_fast
        st_slot st_out st_crest st_board_name st_doorA st_doorB st_doorC st_doorD st_doorE st_doorF st_doorG st_doorH st_terminal
    """),
    LAMINATE:group("""
        can_directory arr_noentry dep_notice dep_currency dep_scan dep_kiosk_crest dep_kiosk_reader dep_kiosk_spine dep_kiosk_label st_fare_jr st_fare_nk st_frame_D st_frame_E
        st_plan st_network st_journey st_post air_map_s air_map_n
    """),
    PAPER:group("""
        arc_cake arc_box arc_spring arc_bay arc_sencha shop_paper shop_season
        air_cart_card shop_tags shop_folio shop_marks shop_slat dep_web
        st_notice st_card0 st_card1 st_card2 st_tender
    """),
    LCD:group("""
        air_board dep_flights_a dep_flights_b
        can_screen arr_domestic arr_flights st_valid st_stop st_machine st_counter
        st_board st_dept_jr st_dept_nk st_atm_lcd shop_register seat_pass seat_group
    """),
    MEDIA:group("shop_wrap"),
    WASHI:group("st_garden0 st_garden1 st_garden2 st_garden3"),
    SLEEP:group("dep_lcd_off"),
    TOUCH:group("dep_bagui dep_kiosk dep_kiosk_blue dep_kg")
}
_EXACT={key:finish for finish,keys in _FIXED.items() for key in keys}
assert len(_EXACT)==sum(map(len,_FIXED.values()))
_PREFIX=(
    (WAY,('shop_way_',)),
    (LETTERS,('shop_lit_',)),
    (MEDIA,('shop_media_',)),
    (PAPER,('shop_print_',)),
    (TOUCH,('shop_touch_',)),
    (MONITOR,('dep_lcd_desk_','dep_tower_','dep_link_')),
    (LCD,('flight_','arr_lcd_','dep_lcd_','arc_lcd_','can_lcd_')),
    (LETTERS,('arr_lit_','arc_lit_','can_lit_')),
    (WAY,('k_transfer_', 'arr_door','k_letter','dep_num','dep_beacon_')),
    (PAPER,('can_case','can_leaflet','can_notice','can_help')),
    (LAMINATE,('can_map','can_directory','can_route')),
    (ENAMEL,('arr_panel_','arc_panel_','st_window','air_wing_','can_')),
    (LAMINATE,('air_map_','st_street_','st_fence_')),
    (PAPER,('arr_print_','arc_print_','air_packs','air_gallery_')),
    (PAINT,('paint_',)),
)

_ZONES=frozenset('dom domestic wingin ingress reclaim service amenities lounge cars roadstock aero t2 food curb busgate wstop card screening'.split())
_SURFACE={'way':WAY,'lit':LETTERS,'lcd':LCD,'touch':TOUCH,'monitor':MONITOR,'media':MEDIA,
          'print':PAPER,'film':LAMINATE,'panel':ENAMEL,'sleep':SLEEP}

def sign_finish(key,mesh):
    if key.startswith('air_gate') and key[8:].isdigit():
        return STAND if mesh.startswith('island.apron.bridge.') else GATE
    if key in _EXACT:return _EXACT[key]
    zone,_,code=key.partition('_')
    if zone in _ZONES:return _SURFACE.get(code.partition('_')[0],ENAMEL)
    for finish,prefixes in _PREFIX:
        if key.startswith(prefixes):return finish
    raise ValueError(f"Choose a finish for {key} in {mesh}")
