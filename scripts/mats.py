import bpy
T='/home/claude/m2/tex/'
def img(n,cs='sRGB'):
    i=bpy.data.images.get(n) or bpy.data.images.load(T+n); i.colorspace_settings.name=cs; return i
def apply(_=None,cycles=True):
    def mat(n,bc,me=0,ro=.5,coat=0,tr=0,em=None,es=1,al=1,tex=None,etex=None,spec=.5,ior=1.5):
        m=bpy.data.materials.get(n)
        if not m: return
        nt=m.node_tree; nt.nodes.clear(); b=nt.nodes.new('ShaderNodeBsdfPrincipled'); o=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(b.outputs[0],o.inputs[0])
        s=lambda k,v:b.inputs[k].__setattr__('default_value',v)
        s('Base Color',(*bc,1));s('Metallic',me);s('Roughness',ro);s('Coat Weight',coat);s('Coat Roughness',.015);s('Transmission Weight',tr);s('Alpha',al);s('IOR',ior);s('Specular IOR Level',spec)
        if em: s('Emission Color',(*em,1));s('Emission Strength',es)
        else: s('Emission Strength',0)
        if tex: t=nt.nodes.new('ShaderNodeTexImage'); t.image=img(tex); nt.links.new(t.outputs[0],b.inputs['Base Color'])
        if etex: t=nt.nodes.new('ShaderNodeTexImage'); t.image=img(etex); nt.links.new(t.outputs[0],b.inputs['Emission Color']); s('Emission Strength',es)
        return m,b,nt
    p=mat('Paint',(.0045,.105,.335),.72,.30,1)
    if cycles and p:
        m,b,nt=p; N=nt.nodes; L=nt.links
        tc=N.new('ShaderNodeTexCoord'); v=N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=2600; L.new(tc.outputs['Object'],v.inputs['Vector'])
        nm=N.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value=.10
        mix=N.new('ShaderNodeMix'); mix.data_type='RGBA'; mix.inputs[0].default_value=.5; mix.inputs[6].default_value=(.5,.5,1,1); L.new(v.outputs['Color'],mix.inputs[7])
        sep=N.new('ShaderNodeVectorMath'); sep.operation='SUBTRACT'; L.new(v.outputs['Color'],sep.inputs[0]); sep.inputs[1].default_value=(.5,.5,.5)
        ge=N.new('ShaderNodeNewGeometry'); sc=N.new('ShaderNodeVectorMath'); sc.operation='SCALE'; sc.inputs['Scale'].default_value=.10; L.new(sep.outputs[0],sc.inputs[0]); ad=N.new('ShaderNodeVectorMath'); ad.operation='ADD'; L.new(ge.outputs['Normal'],ad.inputs[0]); L.new(sc.outputs[0],ad.inputs[1]); no=N.new('ShaderNodeVectorMath'); no.operation='NORMALIZE'; L.new(ad.outputs[0],no.inputs[0]); L.new(no.outputs[0],b.inputs['Normal'])
        lw=N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.35; cr=N.new('ShaderNodeMix'); cr.data_type='RGBA'; cr.inputs[6].default_value=(.0055,.135,.40,1); cr.inputs[7].default_value=(.002,.045,.20,1); L.new(lw.outputs['Facing'],cr.inputs[0]); L.new(cr.outputs[2],b.inputs['Base Color'])
        N.remove(nm); N.remove(mix)
    mat('BlackGloss',(.005,.005,.006),0,.07,1); mat('BlackSatin',(.013,.013,.014),0,.42); mat('ShadowTrim',(.016,.016,.018),.2,.28,.3); mat('Dark',(.003,.003,.003),0,.85)
    mat('Radiator',(.03,.03,.03),.5,.55); mat('RedReflector',(.42,.006,.012),0,.18,1); mat('BlackChrome',(.035,.035,.04),1,.16); mat('ExhaustInner',(.06,.05,.04),.9,.45); mat('Frit',(.003,.003,.003),0,.25)
    mat('GlassSide',(.90,.94,.93),0,0,0,1,ior=1.12); mat('GlassWS',(.92,.95,.94),0,0,0,1,ior=1.12); mat('GlassTint',(.22,.23,.24),0,0,0,1,ior=1.15); mat('GlassLamp',(.98,.98,.98),0,0,0,1,ior=1.12)
    mat('Gap',(.002,.002,.002),0,.9,spec=.1); mat('WiperBlack',(.010,.010,.011),0,.6,spec=.3); mat('Headliner',(.075,.075,.078),0,.9); mat('Chrome',(.75,.76,.78),1,.12); mat('Silver',(.55,.56,.58),1,.30)
    mat('BadgeRear',(1,1,1),.1,.22,1,tex='badge_rear.png'); mat('BadgeWheel',(1,1,1),.1,.22,1,tex='badge_wheel.png'); mat('PlateFront',(1,1,1),0,.35,.3,tex='plate_front.png'); mat('PlateRear',(1,1,1),0,.35,.3,tex='plate_rear.png')
    mat('MBlue',(.03,.22,.62),0,.2,1); mat('MNavy',(.008,.02,.16),0,.2,1); mat('MRed',(.60,.012,.018),0,.2,1)
    mat('LampDark',(.010,.010,.011),.2,.30); mat('LampChrome',(.42,.43,.45),1,.16); mat('LampLens',(.10,.11,.12),.3,.03,1); mat('LightRing',(.78,.80,.82),0,.12,.6,em=(1,.97,.92),es=.05); mat('LightBrow',(.92,.93,.94),0,.40,.4,em=(1,.98,.95),es=.10)
    mat('TailLamp',(1,1,1),0,.10,1,tex='tail.png',etex='tail_em.png',es=.0)
    mat('AlloyFace',(.82,.81,.79),.70,.36,.5); mat('AlloyBlack',(.006,.006,.007),.1,.10,1); mat('BoltBlack',(.02,.02,.02),.6,.35); mat('Tyre',(.013,.013,.0135),0,.82,spec=.25); mat('BrakeDisc',(.40,.40,.40),1,.33); mat('DiscHat',(.22,.22,.22),.9,.5); mat('Caliper',(.004,.035,.32),.15,.22,1)
    mat('MirrorGlass',(.8,.82,.85),1,.01); mat('Leather',(.022,.022,.025),0,.48,0,spec=.3); mat('Alcantara',(.032,.032,.035),0,.95); mat('DashSoft',(.026,.026,.028),0,.68,spec=.25); mat('Carpet',(.020,.020,.022),0,1); mat('Mat',(.026,.026,.028),0,1); mat('Carbon',(.04,.04,.042),.3,.25,1,); mat('StitchBlue',(.05,.32,.72),0,.7); mat('StitchRed',(.6,.03,.04),0,.7); mat('SeatStripe',(.03,.16,.32),0,.7); mat('RedBtn',(.6,.01,.01),0,.4); mat('Speaker',(.02,.02,.02),.6,.5)
    mat('PaintInner',(.006,.095,.26),.35,.42,.2); mat('HoodPad',(.012,.012,.013),0,.9); mat('Engine',(1,1,1),0,.45,0,tex='engine.jpg',spec=.4); mat('EngineTube',(1,1,1),0,.28,.5,tex='engine.jpg',spec=.5)
    mat('Gauges',(1,1,1),0,.3,0,tex='gauges.png',etex='gauges.png',es=.6); mat('Screen',(1,1,1),0,.15,1,tex='screen.png',etex='screen.png',es=.8)

    # ---------- track
    def tex(n,t,nt_=None,rt=None,ro=.8,k=1.,ns=1.,spec=.5,alpha=False,tint=None,me=0):
        r=mat(n,(1,1,1),me,ro,spec=spec)
        if not r: return
        m,b,nt=r; N=nt.nodes;L=nt.links; i=N.new('ShaderNodeTexImage'); i.image=img(t); L.new(i.outputs[0],b.inputs['Base Color'])
        if tint:
            mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; mx.inputs[7].default_value=(*tint,1); L.new(i.outputs[0],mx.inputs[6]); L.new(mx.outputs[2],b.inputs['Base Color'])
        if nt_: j=N.new('ShaderNodeTexImage'); j.image=img(nt_,'Non-Color'); q=N.new('ShaderNodeNormalMap'); q.inputs['Strength'].default_value=ns; L.new(j.outputs[0],q.inputs['Color']); L.new(q.outputs[0],b.inputs['Normal'])
        if rt: j=N.new('ShaderNodeTexImage'); j.image=img(rt,'Non-Color'); L.new(j.outputs[0],b.inputs['Roughness'])
        if alpha: L.new(i.outputs[1],b.inputs['Alpha'])
    tex('Asphalt','asphalt.jpg','asphalt_n.jpg','asphalt_r.jpg',ns=.8); tex('Asphalt2','asphalt.jpg','asphalt_n.jpg',ro=.9,ns=.5)
    tex('Grass','grass.jpg','grass_n.jpg',ro=.85,ns=.8,spec=.2); tex('Concrete','concrete.jpg',ro=.88); tex('RoadPaint','roadpaint.png',ro=.62,alpha=True); tex('KerbWhite','roadpaint.png',ro=.6); tex('KerbRed','roadpaint.png',ro=.55,tint=(.62,.025,.022))
    tex('Rubber','rubber.png',ro=.55,alpha=True); tex('RaceLine','line.png',ro=.6,alpha=True); tex('Fence','fence.png',ro=.4,alpha=True,me=.6); tex('Boards','boards.jpg',ro=.35); tex('PitFace','pit.jpg',ro=.35)
    mat('RoadBlack',(.012,.012,.012),0,.7); mat('GrassBlade',(.075,.125,.022),0,.6,spec=.3); mat('Galv',(.42,.43,.44),.85,.42); mat('SeatBlue',(.012,.05,.22),0,.45); mat('SeatWhite',(.6,.6,.6),0,.45); mat('SeatRed',(.42,.02,.025),0,.45)
    mat('RoofWhite',(.62,.63,.64),0,.5); mat('SteelWhite',(.60,.61,.62),.1,.4); mat('PanelBlue',(.010,.035,.13),0,.35); mat('PanelGrey',(.35,.36,.37),0,.6); mat('PanelBlack',(.010,.010,.011),0,.4); mat('SignWhite',(.85,.85,.85),0,.5); mat('StartLight',(.20,.004,.004),0,.2,1,em=(1,.03,.02),es=0)
