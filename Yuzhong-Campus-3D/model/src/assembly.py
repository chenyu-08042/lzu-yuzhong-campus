"""Run with Python 3.11+ in an environment with numpy, scipy, shapely and mapbox-earcut."""
from ground import *
def assemble():
 m=Model()
 info=dict(units='metres',axes='East North Up, relative Z',originWGS84=[104.1535302,35.9434881],ground='See road_network.json for additive elevation knots. Asphalt z0, footways +0.114 and grass -0.05 metres relative to grade.',materials=['masonry','glass','water','vegetation','terrain','light','road','metal','lettering','sport'])
 features={'天山堂':(150,-39.5,25),'昆仑堂':(-115,-121,33),'学24':(-370,-206,25),'学25':(-370,-243,25),'博物馆':(-228,-232,17),'中心广场':(75,-118,0),'至公楼':(354,-110,59),'正门':(687,-105,8),'坚守·奋斗':(611,-105.7,5.8),'秦岭堂':(165,-248,28),'陇山堂':(-15,-253,29),'贺兰堂':(-7,-18,23),'东区田径场':(607,180,0),'西区田径场':(-446,341,0),'南部运动场':(262,-436,0),'明远楼·数理核学组团':(-656,65,34),'宏远楼':(552,-228,26),'游泳馆':(-496,191,15),'致远楼·推定位置':(2,340,36),'闻韶楼':(540,-368,15)}
 info['landmarks']={name:[x,y,round(z(x,y),3),h] for name,(x,y,h) in features.items()}
 (O/'anchors.json').write_text(json.dumps(info,ensure_ascii=False,indent=2),encoding='utf8')
 terrain(m);print('terrain',flush=True)
 roads_d=roads(m);print('roads',flush=True)
 sports=athletics(m);print('sports',flush=True)
 if (D/'landmarks.py').exists():
  from landmarks import architecture
  buildings=architecture(m)
  if os.environ.get('SURVEY'):m.save('survey');return
  if (D/'landscape.py').exists():
   from landscape import plant
   plant(m,buildings,roads_d,sports)
 m.save('campus' if (D/'landmarks.py').exists() else 'ground')
if __name__=='__main__': assemble()
