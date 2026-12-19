"""Set meaningful initial framing for details scattered across multiple city blocks.
These are viewer-only camera targets. Vertices and export origins stay unchanged.
"""
import numpy as np
# Entry fields: caption, focus component, view from south (+ towards east), elevation,
# optional local ENU sampling rectangle (east, north, half-size east, half-size north).
DETAILS={
    29:[('西区田径场',10,61,38),('西区看台',193,110,18),('东区田径场',9,116,43),
        ('南部运动场',11,42,47),('场边围栏',195,24,12,(607,88.4,10,2))],
    30:[('东区篮球场',13,31,54),('网球场',14,22,44),('西区篮球场',12,61,46),
        ('篮圈与篮板',196,29,22,(353,184.5,3,2))],
    31:[('自行车存放处',197,31,23,(-149,-8,5.0,1.64))],
    34:[('学 9 与学 15',35,39,28,(-252,276,69,20)),
        ('公寓 1–2 号',49,20,33),('公寓 5–7 号',73,16,38)],
    35:[('教师住宅',34,35,25,(24,188,40,43)),('教 13',42,125,40)],
    36:[('东南组团',142,29,28,(150,-430,58,50)),('西南建筑群',145,38,25)],
    40:[('广场铺装',8,165,62,(75,-118,30,32)),('庭前自行车',210,106,28,(-91,-105,7,7))],
    41:[('安亭大道',208,18,10,(81,-171,4,6)),('树帜大道',208,18,9,(92,-47,5,5)),
        ('林荫道路灯',207,35,14,(-59,-180,7,7)),('路灯和长椅',207,23,14,(-311,-190,7,6))],
    42:[('路口指示牌',216,17,11,(-78,58.2,3,3)),('东部路灯',212,56,26,(451,-138,8,10)),
        ('南区小水面',213,108,36),('花境长椅',214,36,24,(580,-130,9,5)),
        ('树池旁单车',215,48,23,(-400,100,9,9)),('南区连廊',217,131,36,(74,-261,13,8))],
    43:[('综合用房',38,19,27),('校园配套',53,31,21),('学 23',54,35,22)],
}
def details(number,src,doc):
    if number not in DETAILS:return []
    b=src.read_bytes()
    length=int.from_bytes(b[12:16],'little')
    data=memoryview(b)[28+length:]
    origin=np.asarray(doc['scenes'][0]['extras']['placementGLTF'])
    parts={n['extras']['component']:n for n in doc['nodes'] if 'mesh' in n}
    def points(ref):
        q=parts[ref]
        out=[]
        for prim in doc['meshes'][q['mesh']]['primitives']:
            a=doc['accessors'][prim['attributes']['POSITION']]
            assert a['componentType']==5126 and a['type']=='VEC3'
            view=doc['bufferViews'][a['bufferView']]
            p=view.get('byteOffset',0)+a.get('byteOffset',0)
            local=np.frombuffer(data,'<f4',count=3*a['count'],offset=p).reshape(-1,3)
            out.append(local+q.get('translation',[0,0,0]))
        return np.concatenate(out)
    seen={}
    views=[]
    for name,ref,yaw,pitch,*region in DETAILS[number]:
        if ref not in seen:seen[ref]=points(ref)
        pts=seen[ref]
        if region:
            e,n,w,h=region[0]
            u,v=e-origin[0],-n-origin[2]
            pts=pts[(abs(pts[:,0]-u)<w)&(abs(pts[:,2]-v)<h)]
            if len(pts)<3:raise ValueError((number,name,'empty camera'))
        lo=pts.min(0);hi=pts.max(0)
        if region and number in (34,35,36):
            lo[0]=u-w;lo[2]=v-h;hi[0]=u+w;hi[2]=v+h
        # In the overview, prefer the main sports venue over the shared long
        # fencing mesh. Its own entry remains available after isolation.
        views.append(dict(label=name,id=ref,angle=[yaw,pitch],lo=lo.round(5).tolist(),
                    hi=hi.round(5).tolist(),isolated=ref in (195,196)))
    return views
