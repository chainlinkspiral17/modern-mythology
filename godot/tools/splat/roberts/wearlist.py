import os; ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..')); RB=os.environ.get('RB','.')      # RB: the work folder (orig/, plates/, fix.json, plates.json, things.npz)
import json
R=RB+'/'; f=json.load(open(R+'fix.json'))
dark=dict(cloth='wood',px=2000,level=.55,blur=.10,light=.75)
CR=[192,150,101]
f['wear']=[
 dict(cloth='plaster',px=380,col=[164,120,74],light=1.,lit=2.1,dark=.70,sunny=1.,blur=.022,vary=0,form=.06,of=['Wall_N','Wall_E','Wall_S','Partition_Walls','Back_Hall_Walls']),
 dict(cloth='plaster',px=380,col=[164,120,74],light=1.,lit=1.35,dark=.70,sunny=1.,blur=.05,vary=0,form=.06,of=['Wall_W']),
 dict(dark,of=['Stool_','Chair_','Dining_Table','Hall_Table','Foyer_Bench','Coffee_Table','Side_Table','TV_Cabinet','Living_Bookcase','Cookbooks_Bookcase'],but=['Things','Porch']),
 dict(dark,of=['Hutch','Yarn_Shelves'],but=['Things'],long=[.30,9]),
 dict(dark,of=['Mouldings'],box=[-9,2.3,-13,9,6,1]), dict(cloth='cream',px=700,col=CR,level=.5,vary=.02,of=['Mouldings'],box=[-9,-.1,-13,9,.4,1]),
 dict(cloth='chips',px=900,col=CR,level=.45,blur=.07,light=.75,dark=.62,lit=1.55,vary=.02,of=['Upper_Cupboards','Base_Cabinets','Hood_Body','Sideboard','Island','Door_Casings','Window_Sashes','E_Sill','Dining_Dado','Back_Hall_Trim','Back_Hall_Window','Back_Hall_Door','Back_Door'],but=['Things','Glass','Pendant'],long=[.15,9]),
 dict(cloth='cream',px=700,col=CR,level=.5,vary=.02,dark=.55,blur=.06,of=['Pantry_Shelves'],long=[.45,9]),
 dict(cloth='butcher',px=420,col=[142,92,52],level=.2,vary=.02,dark=.6,light=.7,blur=.06,of=['Counter_Top']), dict(cloth='butcher',px=420,col=[142,92,52],level=.2,vary=.02,dark=.6,light=.7,blur=.06,of=['Island'],but=['Things','Pendant'],box=[-9,.87,-9,9,.945,0]), dict(cloth='butcher',px=420,col=[142,92,52],level=.2,vary=.02,dark=.6,light=.7,blur=.06,of=['Sideboard'],but=['Things'],box=[-9,.80,-9,9,1.2,0]),
 dict(cloth='enamel',px=700,level=.5,blur=.08,light=.75,dark=.66,lit=1.5,vary=.01,of=['Fridge_Body','Stove_Body','Sink_Basin','Kitchen_Bin'],long=[.16,9]),
 dict(cloth='bronze',px=1500,light=.5,of=['Upper_Cupboards','Base_Cabinets','Sideboard','Island','Fridge_Body','Kitchen_Bin','Back_Hall_Door','Back_Door'],but=['Things','Glass','Pendant'],long=[0,.15]),
 dict(cloth='bronze',px=1500,light=.5,of=['Sink_Faucet','Coat_Hooks','S_Window_Rods','Floor_Lamp'],long=[0,1.0]), dict(dark,of=['Coat_Hooks'],long=[.6,9]),
 dict(cloth='chips',px=900,level=.35,light=.75,col=[106,112,84],vary=.02,dark=.6,blur=.06,of=['Front_Door','Spare_Door'],long=[.15,9]), dict(cloth='bronze',px=1500,light=.5,of=['Front_Door','Spare_Door'],long=[0,.15]),
 dict(cloth='oak',px=750,level=.4,blur=.08,of=['Loom_Frame','Loom_Bench','Loom_Shuttle']),
 dict(of=['Pantry_Shelves'],long=[0,.45],bands=.03,rich=.35,blur=.05,light=.5), dict(of=['Hutch','Yarn_Shelves'],but=['Things'],long=[0,.30],rich=.5,blur=.05,light=.5),
 dict(dark,of=['FPhoto','Gal','DPhoto','TVPic','Foyer_Photo','Gallery_','Dining_Photo','TV_Frame'],rim=.019,vary=.02), dict(dark,of=['Foyer_Mirror_Frame','Mirror'],but=['Glass','Backing']), dict(of=['Foyer_Mirror_Backing'],col=[150,118,78],blur=.10,light=1.,vary=0),
 dict(cloth='cream',px=700,col=CR,vary=.02,dark=.55,blur=.06,light=.8,of=['Back_Hall_Stair']), dict(dark,of=['Back_Hall_Stair'],high=[0,.07],long=[.5,9]), dict(dark,of=['Back_Hall_Stair'],long=[1.6,9],high=[2.3,2.6]), dict(dark,of=['Back_Hall_Stair'],high=[1.09,1.12]),
 dict(of=['Armchair'],blur=.05,light=.9,vary=.02), dict(of=['Sofa'],same=True,but=['Quilt'],long=[.5,9],col=[196,160,116],blur=.05,light=.9,vary=.01), dict(dark,of=['TV_Case'],long=[.45,9]), dict(of=['Pendant','Side_Lamp','Floor_Lamp'],bands=.02,rich=.6,blur=.05,light=.5,vary=0),
 dict(of=['Living_Books','Cookbooks_Books'],blur=.06,light=.5,vary=.10),
 dict(of=['Counter_Things','Dining_Table_Things','Hutch_Top_Things','Cookbooks_Top_Things','Living_Top_Things','Sideboard_Things','Coffee_Table_Things','Island_Things','Pinecone_Bowl','Hall_Keys'],bands=.012,blur=.03,light=.7),
 dict(of=['Unopened_Mail'],col=[214,186,142],blur=.05,light=.2,vary=.05),
 dict(of=['Plants','Fridge_Plant','Cabinet_Top_Things','Living_Big_Plant','Spare_Sill_Plant'],blur=.05,light=.8,vary=.14,leaf=True),
 dict(of=['Dining_Curtains','Living_Curtains'],same=True,col=[206,180,138],blur=.05,light=.8,vary=.02),
 dict(of=['Sink_Squares'],same=True,col=[222,190,140],blur=.06,light=.6,dark=.7,lit=1.45,vary=.03,long=[0,.3]),
 dict(of=['Island_Things'],box=[-0.24, 0.963, -4.877, -0.178, 1.041, -4.803],same=True,col=[206, 118, 44],blur=.05,light=.7,vary=.03),
 dict(of=['Island_Things'],box=[-0.177, 0.963, -4.938, -0.102, 1.041, -4.866],same=True,col=[214, 166, 62],blur=.05,light=.7,vary=.03),
 dict(of=['Island_Things'],box=[-0.177, 0.963, -4.815, -0.104, 1.041, -4.741],same=True,col=[150, 58, 38],blur=.05,light=.7,vary=.03),
 dict(of=['Island_Things'],box=[-0.116, 0.963, -4.877, -0.04, 1.041, -4.804],same=True,col=[204, 112, 42],blur=.05,light=.7,vary=.03),
 dict(of=['Island_Things'],box=[-0.178, 1.042, -4.877, -0.102, 1.084, -4.803],same=True,col=[210, 124, 46],blur=.05,light=.7,vary=.03),
 # the dining table as angle 13 has it (the cloth itself is mint in the set and the paint goes over it, so its cream is mixed redder): cream linen with red stripes, daisies, yellow and mauve, in green leaves
 dict(of=['Dining_Table_Things'],box=[2.7,.75,-2.36,3.86,.7665,-1.96],long=[1.0,1.3],same=True,col=[250,192,128],blur=.06,light=.8,vary=.0),
 *[dict(of=['Dining_Table_Things'],box=[2.7,.75,z,3.86,.7665,z+w],long=[1.0,1.3],same=True,col=[206,84,55],blur=.06,light=.8,vary=.0) for z,w in ((-2.312,.010),(-2.292,.004),(-2.032,.004),(-2.018,.010))],
 dict(of=['Dining_Table_Things'],box=[3.07,.948,-2.38,3.5,1.30,-1.96],long=[0,.45],same=True,col=[84,98,48],blur=.05,light=.6,vary=.12),
 *[dict(of=['Dining_Table_Things'],box=[x0,1.185,-2.38,x1,1.30,-1.96],high=[.0108,.0118],same=True,col=c,blur=.05,light=.4,vary=.05) for x0,x1,c in ((3.10,3.236,[218,172,70]),(3.236,3.322,[226,212,182]),(3.322,3.42,[138,98,124]))],
 dict(of=['Work_Boots'],col=[104,70,44],blur=.03,light=.9,vary=.05),
 dict(of=['Hung_Garment'],bands=.05,blur=.03,light=.9,vary=.02),
]
[f['drop'].append(x) for x in ('Foyer_Hung_Garment','Back_Hung_Garment') if x not in f['drop']]
json.dump(f,open(R+'fix.json','w'))
P=json.load(open(R+'plates.json')); P=[p for p in P if p['name']!='base']; json.dump(P,open(R+'plates.json','w'),indent=1)
