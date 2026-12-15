# Per-mod settings for the RGE sister-mod generator.
MODS = {
 'deeprosegold': dict(
    name='Deep Rose Gold Equipment', short='Drg', prefix='deep_rose', repo='deep-rose-gold-equipment',
    desc="Upgrades Rose Gold Equipment's tools and armor to deep rose gold: echo shards, the warden's sonic boom and echolocation. Requires Rose Gold Equipment.",
    hue=172, sat=0.38,   # pastel teal
    effect='deep_rosey', effect_name='Deepsight', word='Deep', effect_desc='Answers hits with a sonic boom and hears every mob nearby',
    glint=((255,255,255),(224,255,242),(176,236,216)),   # armor shine wave: core, middle, edge
    tex=dict(ramp='softmint', sat=1.0, light=0.0, outline=0.30, rge_outline=0.5),   # Jake 2026-12-15: soft mint, outline half RGE's
    effect_color='0x6FC9C0',
    repair='minecraft:echo_shard',
    # Jake 2026-12-15: no resin, 1 ingot per craft; template copy = 7 echo shards around cobbled deepslate
    ingot_recipe=['minecraft:echo_shard']*4 + ['rosegoldequipment:rose_gold_ingot']*4, ingot_count=1,
    template_copy=dict(below='minecraft:cobbled_deepslate', around='minecraft:echo_shard'),
    potion=dict(id='deep_vision', name='Deep Vision', cls='DeepVisionEffect', reagent='echo_shard', color='0x2F8F8A', icon='night_vision',
                desc="Sense mobs through walls, like the full set's echolocation",
                doc='echolocation without the armor. Does nothing by itself; client/Echolocation checks for it.'),
    template_sources=[('chests/ancient_city', 0.2), ('entities/warden', 1.0)],
    configs=[  # (key, type, default, min, max, name, tooltip)
      ('sonic_counter_chance','double',0.25,0.0,1.0,'Sonic Counter Chance','Chance (0-1) that something hitting you gets a sonic boom back.'),
      ('sonic_counter_damage','double',6.0,0.0,100.0,'Sonic Counter Damage','Damage of the sonic boom (ignores armor and shields, like the warden\'s). 2 = one heart.'),
      ('sonic_counter_cooldown','int',60,0,1200,'Sonic Counter Cooldown','Ticks between sonic booms (20 = 1 second).'),
      ('echolocation','bool',True,None,None,'Echolocation','Wearing the full set lets you sense mobs through walls: a heartbeat sends out a ring, and noisy mobs glow.'),
      ('echolocation_sneak_only','bool',False,None,None,'Echolocation Only While Sneaking','Only sense mobs while sneaking.'),
      ('echolocation_range','double',32.0,4.0,64.0,'Echolocation Range','How far (blocks) you sense mobs.'),
      ('echolocation_full_glow','double',8.0,0.0,64.0,'Full Glow Distance','Mobs this close (blocks) glow brightest; farther ones fade.'),
      ('heartbeat_interval','int',100,20,1200,'Heartbeat Interval','Ticks between heartbeats (20 = 1 second).'),
      ('set_bonus_effect','bool',True,None,None,'Show Deepsight Effect',"Show the 'Deepsight' effect while the full set is worn. The bonus works either way."),
    ]),
 'creakingrosegold': dict(
    name='Creaking Rose Gold Equipment', short='Crg', prefix='creaking_rose', repo='creaking-rose-gold',
    desc="Upgrades Rose Gold Equipment's tools and armor to creaking rose gold: armor that shrugs off hits like a creaking. Requires Rose Gold Equipment.",
    hue=14, sat=0.62,    # pinkish orange pastel
    effect='creaking_rosey', effect_name='Creaky', word='Creaky', effect_desc='Sometimes shrugs off a hit completely, more often while sneaking',
    glint=((255,252,244),(255,228,214),(250,196,182)),
    tex=dict(ramp='creakyrose', sat=1.0, light=0.0, outline=0.30, rge_outline=1.0),  # Jake 2026-12-15: rosey creamsicle, RGE's outline
    effect_color='0xF0A487',
    # Jake 2026-12-15: every resin use is the smelted resin brick, not the raw clump; no pale oak log in the ingot; 1 ingot per craft
    repair='minecraft:resin_brick',
    ingot_recipe=['minecraft:resin_brick']*4 + ['rosegoldequipment:rose_gold_ingot']*4, ingot_count=1,
    template_copy=dict(below='minecraft:pale_oak_log', around='minecraft:resin_brick'),
    potion=dict(id='creaking', name='Creaking', cls='CreakingEffect', reagent='resin_brick', color='0xE8885E', icon='resistance',
                desc="Sometimes shrugs off a hit completely, like the full set's deflect",
                doc='deflect without the armor. Does nothing by itself; effect/Deflect checks for it.'),
    template_sources=[('chests/woodland_mansion', 0.25)],
    configs=[
      ('deflect_chance','double',0.25,0.0,1.0,'Deflect Chance','Chance (0-1) that a hit from a mob or player does no damage at all.'),
      ('sneak_deflect_multiplier','double',2.0,0.0,10.0,'Sneaking Multiplier','The deflect chance is multiplied by this while sneaking (2 = 25% becomes 50%).'),
      ('set_bonus_effect','bool',True,None,None,'Show Creaky Effect',"Show the 'Creaky' effect while the full set is worn. The bonus works either way."),
    ]),
}
ENCHANTABILITY = 45   # rose gold's (Jake: the comical 45 for everything)
TOOLS = ['sword','pickaxe','shovel','axe','hoe']
ARMOR = ['helmet','chestplate','leggings','boots']
TOOL_TAGS = {'sword':'swords','pickaxe':'pickaxes','axe':'axes','shovel':'shovels','hoe':'hoes','spear':'spears',
             'helmet':'head_armor','chestplate':'chest_armor','leggings':'leg_armor','boots':'foot_armor'}
SPEAR = {'mc/1.21.11':'1.0F, 1.0F, 0.55F, 2.75F, 7.75F, 6.75F, 5.1F, 11.0F, 4.6F',
         'mc/26.1':'1.0F, 1.0F, 0.55F, 2.75F, 10.5F, 6.75F, 5.1F, 11.0F, 4.6F',
         'mc/26.2':'1.0F, 1.0F, 0.55F, 2.75F, 10.5F, 6.75F, 5.1F, 11.0F, 4.6F',
         'mc/26.3':'1.0F, 1.0F, 0.55F, 2.75F, 10.5F, 6.75F, 5.1F, 11.0F, 4.6F'}
