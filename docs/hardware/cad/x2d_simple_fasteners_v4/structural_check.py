# 实际落座时还有前承托，表中的零角推力是刚离座单侧极限。
# 未知电机堵转或冲击可能超过条件需求，本稿不给结构最大荷载。
# 单耳受力点取该耳轴承中心，避免把中央半载人为变成扭矩。
# 后轴单搭接仍有承压中心偏置，其等效力偶另列，不混成正应力。
# 名义梁正应力不含三维孔边集中、扭转或层间破坏。
# 合壳工具井薄外壁与中段轴向夹紧实体分开测，不能同一载荷硬套。
# 铜柱五十毫米只是CAD设定，实际长度截面和预紧未知。
# 侧框外张构成三维闭合路径，但空中节点直线不能冒充实心斜撑。
# 截面中扎带耳不能并入上方独立平耳的梁惯性矩。
# 基底例子取最低接触候选点均值，不叫真实CG或已证轴心。
# 固定质量零点七是历史输入，移除旧板后的实装应复称。
# 所有新增附件可能提供或消耗恢复矩，需要分别称重定位。
# 临界投影代数相等只返回中性，不包装成硬件通过。
# 打印件几何质心权重来自实体体积，壁数和填充差异仍会改变实际CG。
# 缺少真实材料数据时，许用应力、弹性模量和安全系数均保留未知。
# 本轮结论是审查证据和实测门槛，不提升额定载荷或OKR。
"""v4结构载荷、实际截面与条件倾覆专项复算。"""
# 本轮只读已验收几何，不重复导出或把碰撞检查当强度证据。
# 力用牛顿、距离用毫米、应力需求用牛顿每平方毫米。
# PETG牌号、模量、许用应力和实际切片截面未知，不计算安全系数。
# STL体积只作几何权重，不能乘百分之二十推实际打印质量。
# 后轴和执行器属于内力，整车倾覆只纳入外部重力。
# 放平落座与刚离座的接触状态分别计算，不把推举力套给运输。
# 中央推杆滚转矩分担为未知冗余，默认不给它承滚转能力信用。
# 侧偏载荷通过两后轴的实际横向间距平衡，不能总是各半。
# 四柱轴向分配只是明确的等刚度场景，柱端弯矩与预紧未知。
# 厂家最低轮胎点只给候选支撑域，真实轮胎压缩和地面需实测。
# 近边界或输入缺失必须返回条件或未知，不能输出已稳定。
from pathlib import Path
import hashlib,json,re,math
import numpy as np
import trimesh

ROOT=Path(__file__).resolve().parent
REPO=ROOT.parents[3]
OUT=ROOT/'exports/structural_check.json'
G=9.80665
P=np.array([-105.,0.,87.]);A=np.array([-40.,0.,73.])
FILES={}


def sha(path):
    # 所有输入哈希来自磁盘实际字节，便于确认审查没有偷偷改图。
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(name,drive=False):
    folder='drive_new' if drive else 'new_parts'
    if name in ['screw','washer']:folder='drive_reused'
    f=ROOT/'exports'/folder/(name+'.stl');FILES[str(f.relative_to(REPO))]=sha(f)
    return trimesh.load_mesh(f,process=True)


def rot(a):
    # 与SCAD负Y旋转完全相同，保持车头抬升、车尾负X卸料。
    c,s=np.cos(np.radians(a)),np.sin(np.radians(a))
    return np.array([[c,0,-s],[0,1,0],[s,0,c]])


def rz(a):
    c,s=np.cos(np.radians(a)),np.sin(np.radians(a))
    return np.array([[c,-s,0],[s,c,0],[0,0,1]])


def state(a):
    # 上铰的局部位置随斗刚体旋转，下铰保持在底框上。
    b=P+rot(a)@np.array([145.,0.,-12.]);length=np.linalg.norm(b-A);u=(b-A)/length
    return b,u,length


def transformed_mesh(name):
    # 从已归零打印网格回到装配坐标，不能直接逆原始打印平移。
    m=load(name);e=m.extents;matrix=np.eye(4)
    if name=='base':matrix[:3,3]=[-115,-102,50]
    elif name=='bucket':
        matrix[:3,:3]=[[0,0,-1],[0,1,0],[1,0,0]];matrix[:3,3]=[75,-95,70]
    elif name=='side_frame_right':matrix[:3,3]=[-42.2,43.3,22]
    elif name=='side_frame_left':matrix[:3,3]=[-42.2,-76,22]
    elif name=='lidar_bracket':matrix[:3,3]=[74,-35,60]
    elif name=='camera_bracket':matrix[:3,3]=[118-e[0],-e[1]/2,0]
    elif name=='carrier_right':matrix[:3,3]=[-59,35,18]
    elif name=='carrier_left':matrix[:3,3]=[-59,-44.5,18]
    elif name=='board_tray':matrix[:3,3]=[-59,-37.5,18.3]
    else:raise AssertionError(name)
    m.apply_transform(matrix);return m


FIXED={name:transformed_mesh(name) for name in ['base','bucket','side_frame_right','side_frame_left','lidar_bracket','camera_bracket','carrier_right','carrier_left','board_tray']}
DRIVER={name:load(name,True) for name in ['lower_shell','upper_shell','slider','input_gear','shaft_cap','screw','washer']}
CLIP=load('board_clip');LINER=load('liner_d7')


def installed(a):
    # 整套打印实体共二十九个；备用衬片、试片、标准件和电子不参与。
    result=[]
    def add(name,volume,cg):result.append({'name':name,'volume_mm3':float(volume),'cg_mm':np.asarray(cg).tolist()})
    for name,m in FIXED.items():
        # 固定件不旋转，斗的质心必须绕后轴而非原点转动。
        cg=m.center_mass
        if name=='bucket':cg=P+rot(a)@(cg-P)
        add(name,m.volume,cg)
    for x,side in [(-47,1),(-47,-1),(-3,1),(-19,-1)]:
        # 负侧前片避接口的偏置保留到几何质心，不能人为镜像平均。
        cg=CLIP.center_mass+[-4,25.5,22.3];cg[0]+=x;cg[1]*=side;add('board_clip',CLIP.volume,cg)
    # 八片同档位衬片左右/内外对称；没有把备选四档同时装车。
    e=LINER.extents;cg=LINER.center_mass+[-e[0]/2,48.4-e[1],21.5]
    for x in [-29,29]:
        for y in [cg[1],86-cg[1],-cg[1],cg[1]-86]:add('liner_d7',LINER.volume,[x+cg[0],y,cg[2]])
    b,u,length=state(a);delta=length-np.linalg.norm(state(0)[0]-A)
    # 执行器局部正轴映射到真实连杆方向，正横轴沿全局正Y。
    r=np.array([[0,-u[2],u[0]],[1,0,0],[0,u[0],u[2]]])
    for name,m in DRIVER.items():
        # 归零策略逐件逆转，复用件与新导出件不能共用半宽平移。
        e=m.extents;p=m.center_mass.copy()
        if name=='lower_shell':q=np.array([p[0]-21.6,-p[2],p[1]-5])
        elif name=='upper_shell':q=np.array([p[0]-21.6,p[2],74.8-p[1]])
        elif name=='slider':q=p+[-10,-8,23+delta]
        elif name=='input_gear':q=rz(360*delta/2+9)@(p+[-e[0]/2,-e[1]/2,2.2])+[20,0,0]
        elif name=='shaft_cap':q=rz(360*delta/2+9)@(p+[9.5-e[0],.3,8.1])+[20,0,0]
        elif name=='screw':q=rz(-360*delta/2)@(p+[0,0,6])
        else:
            for z in [7.4,11.1]:add('printed_thrust_washer',m.volume,A+r@(p+[0,0,z]))
            continue
        add(name,m.volume,A+r@q)
    assert len(result)==29
    volume=sum(v['volume_mm3'] for v in result);cg=sum(v['volume_mm3']*np.array(v['cg_mm']) for v in result)/volume
    # 此平均只描述均匀实体几何；实际质量字段强制留空。
    return {'entities':result,'volume_mm3':volume,'uniform_volume_geometric_cg_mm':cg.tolist(),'mass_kg':None,'mass_status':'unknown; no density or infill multiplier used'}


def point_in(poly,p):
    inside=False
    for a,b in zip(poly,np.roll(poly,-1,axis=0)):
        if (a[1]>p[1])!=(b[1]>p[1]) and p[0]<(b[0]-a[0])*(p[1]-a[1])/(b[1]-a[1])+a[0]:inside=not inside
    return inside


def polygon_terms(v):
    # 鞋带面积和二次矩直接积分，内孔通过嵌套奇偶扣除。
    x,y=v[:,0],v[:,1];xx,yy=np.roll(x,-1),np.roll(y,-1);cross=x*yy-xx*y
    area=np.sum(cross)/2;sign=np.sign(area)
    # 去掉环的行走方向符号，孔的正负由外层嵌套判断决定。
    return sign*np.array([area,np.sum((x+xx)*cross)/6,np.sum((y+yy)*cross)/6,np.sum((x*x+x*xx+xx*xx)*cross)/12,np.sum((y*y+y*yy+yy*yy)*cross)/12])


def section(mesh,axis,value,selector=lambda v:True):
    # 只取实际STL闭合截面；不假定梁仍是未开孔的矩形。
    normal=np.eye(3)[axis];origin=normal*value
    seg=trimesh.intersections.mesh_plane(mesh,normal,origin);axes=[i for i in range(3) if i!=axis]
    edges={};points={}
    key=lambda p:tuple(np.round(p[axes],5))
    for a,b in seg:
        ka,kb=key(a),key(b)
        if ka==kb:continue
        edges.setdefault(ka,[]).append(kb);edges.setdefault(kb,[]).append(ka);points[ka]=a[axes];points[kb]=b[axes]
    assert all(len(v)==2 for v in edges.values()),('截面非简单闭环',axis,value)
    loops=[];unused=set(edges)
    while unused:
        # 一个连通截环只能走回起点，分岔会在前置断言中失败。
        start=next(iter(unused));cur=start;previous=None;loop=[]
        while True:
            loop.append(points[cur]);unused.discard(cur);nxt=[v for v in edges[cur] if v!=previous][0];previous,cur=cur,nxt
            if cur==start:break
            assert len(loop)<len(edges)+1
        poly=np.array(loop)
        if selector(poly):loops.append(poly)
    assert loops,('未截到目标构件',axis,value)
    terms=np.zeros(5)
    for i,poly in enumerate(loops):
        # 每增加一次包含就交替加减，避免把轴孔算成承力材料。
        depth=sum(point_in(other,poly[0]) for j,other in enumerate(loops) if j!=i)
        terms+=(-1)**depth*polygon_terms(poly)
    area,sx,sy,ixx,iyy=terms;cx,cy=sx/area,sy/area;vertices=np.concatenate(loops)
    ix=ixx-area*cx*cx;iy=iyy-area*cy*cy
    # 使用离中性轴最远的边求最小截面模量，防止取单边有利值。
    return {'axis':axis,'at_mm':value,'plane_axes':axes,'area_mm2':float(area),'centroid_plane_mm':[float(cx),float(cy)],'I_first_coordinate_mm4':float(ix),'I_second_coordinate_mm4':float(iy),'S_second_coordinate_min_mm3':float(iy/max(vertices[:,1].max()-cy,cy-vertices[:,1].min())),'S_first_coordinate_min_mm3':float(ix/max(vertices[:,0].max()-cx,cx-vertices[:,0].min())),'bounds_plane_mm':[vertices.min(axis=0).tolist(),vertices.max(axis=0).tolist()],'loops':len(loops),'status':'nominal_CAD_solid_section; actual sliced effective section unknown'}


def ray_axis(mesh,axis,point):
    # 用三角面投影重心坐标做轴向截线，不依赖可选射线索引库。
    tri=mesh.triangles;axes=[k for k in range(3) if k!=axis];v=tri[:,:,axes]
    a=v[:,0,:];u=v[:,1,:]-a;w=v[:,2,:]-a;q=np.asarray(point)[axes]-a
    det=u[:,0]*w[:,1]-u[:,1]*w[:,0];ok=abs(det)>1e-12
    r=np.zeros(len(det));t=r.copy();r[ok]=(q[ok,0]*w[ok,1]-q[ok,1]*w[ok,0])/det[ok];t[ok]=(u[ok,0]*q[ok,1]-u[ok,1]*q[ok,0])/det[ok]
    ok &= (r>=-1e-8)&(t>=-1e-8)&(r+t<=1+1e-8)
    # 同一平面可能被多个三角面命中，去重后才得到真实边界厚度。
    z=tri[:,0,axis]+r*(tri[:,1,axis]-tri[:,0,axis])+t*(tri[:,2,axis]-tri[:,0,axis])
    return np.unique(np.round(z[ok],5)).tolist()


def solve(a,point,mass=.5,bin_mass=0.,drive_mass=0.,roll_fraction=0.):
    # 前托反力取零，代表已经抬起或零角刚离座；不代表落座运输。
    b,u,length=state(a);cargo=P+rot(a)@np.array(point);bin_cg=P+rot(a)@(FIXED['bucket'].center_mass-P)
    parts=installed(a)['entities'];drive=[v for v in parts if v['name'] in DRIVER or v['name']=='printed_thrust_washer']
    gd=sum(v['volume_mm3']*np.array(v['cg_mm']) for v in drive)/sum(v['volume_mm3'] for v in drive)
    cross=lambda r,f:r[0]*f[2]-r[2]*f[0]
    n=np.array([-u[2],0,u[0]]);k=-drive_mass*G*(gd[0]-A[0])/length
    # 驱动自重需横向关节反力，不能仍把有自重推杆视作纯二力杆。
    lever=cross(b-P,u);moment=G*(mass*(cargo[0]-P[0])+bin_mass*(bin_cg[0]-P[0]))
    axial=(moment-k*cross(b-P,n))/lever;fb=axial*u+k*n;weight=(mass+bin_mass)*G
    # 后轴竖向差额同时平衡滚转力矩，允许一侧出现拉住需求。
    roll_moment=G*(mass*cargo[1]+bin_mass*bin_cg[1]);mb=roll_fraction*roll_moment
    hz=weight-fb[2];difference=(roll_moment-mb)/92
    hp=np.array([-fb[0]/2,0,(hz+difference)/2]);hm=np.array([-fb[0]/2,0,(hz-difference)/2])
    # 传动自重侧偏与上铰滚转矩由下铰反矩平衡，是明确场景而非刚度求解。
    ma=np.array([drive_mass*G*gd[1]+mb,0,0]);anchor=-(fb+np.array([0,0,drive_mass*G]));rear=[-hp,-hm]
    forces=anchor+rear[0]+rear[1];moments=np.cross(A,anchor)+np.cross(P+[0,92,0],rear[0])+np.cross(P+[0,-92,0],rear[1])-ma
    # 所有连接内力折回底框后只留下各部分重力的合力与合矩。
    expected_force=np.array([0,0,-(mass+bin_mass+drive_mass)*G]);expected_moment=np.cross(cargo,[0,0,-mass*G])+np.cross(bin_cg,[0,0,-bin_mass*G])+np.cross(gd,[0,0,-drive_mass*G])
    assert np.linalg.norm(forces-expected_force)<1e-9 and np.linalg.norm(moments-expected_moment)<1e-7
    return {'angle_deg':a,'local_payload_mm':point,'payload_world_mm':cargo.tolist(),'actuator_B_mm':b.tolist(),'actuator_direction_A_to_B':u.tolist(),'actuator_length_mm':float(length),'actuator_moment_arm_mm':float(lever),'signed_axial_required_N':float(axial),'on_bucket_actuator_N':fb.tolist(),'on_bucket_rear_plus_N':hp.tolist(),'on_bucket_rear_minus_N':hm.tolist(),'on_frame_A_N':anchor.tolist(),'on_frame_rear_plus_N':rear[0].tolist(),'on_frame_rear_minus_N':rear[1].tolist(),'frame_A_couple_Nmm':(-ma).tolist(),'roll_fraction_to_actuator':roll_fraction,'frame_net_force_N':forces.tolist(),'frame_net_moment_Nmm':moments.tolist(),'force_residual_N':float(np.linalg.norm(forces-expected_force)),'moment_residual_Nmm':float(np.linalg.norm(moments-expected_moment)),'status':'conditional_required_load; not stall/impact maximum; front rests zero; actual roll sharing unknown'}


def seated(point,mass=.5,stop_x=36.,preload=0.):
    # 落座模型明确取中性推杆；未知预紧可改变反力，前托只能受压。
    wp=mass*G;b,u,length=state(0);lever=np.cross(b-P,u)[1]*-1
    front=(wp*point[0]-preload*lever)/(stop_x-P[0]);rear=wp-front-preload*u[2]
    # 负后反力可以由销连接承担；负前托则表示接触已不成立。
    assert front>=-1e-9,'前托不能承受负压力，已离座'
    return {'payload_local_mm':point,'front_rest_x_mm':stop_x,'actuator_preload_assumption_N':preload,'front_pair_compression_N':front,'rear_pair_vertical_N':rear,'status':'conditional_seated; exact split/preload unknown'}


def columns(cg,mass=.5):
    # 只给竖向等刚度场景和排/侧合力，不能代替柱端弯曲与夹持刚度。
    w=mass*G;values=[]
    for x in [-29,29]:
        # 这是一组满足三平衡式的等刚度解，未求解接头转角刚度。
        for y in [-43,43]:values.append({'x':x,'y':y,'vertical_reaction_N':w/4+w*cg[0]*np.sign(x)/(4*29)+w*cg[1]*np.sign(y)/(4*43)})
    assert abs(sum(v['vertical_reaction_N'] for v in values)-w)<1e-10
    assert abs(sum(v['x']*v['vertical_reaction_N'] for v in values)-w*cg[0])<1e-8
    assert abs(sum(v['y']*v['vertical_reaction_N'] for v in values)-w*cg[1])<1e-8
    # 排与侧合力便于显示拉拔趋势，不能反推单个螺母预紧量。
    return {'posts':values,'front_row_N':w*(cg[0]+29)/58,'rear_row_N':w*(29-cg[0])/58,'positive_side_N':w*(cg[1]+43)/86,'negative_side_N':w*(43-cg[1])/86,'status':'equal_axial_stiffness_vertical_only_scenario; negative=tie-down demand; actual joint distribution unknown'}


def hull(v):
    # 仅用于厂家刚性最低点，不把整车外壳包络当轮胎支撑面。
    pts=sorted(set(map(tuple,v)));cross=lambda a,b,c:(b[0]-a[0])*(c[1]-b[1])-(b[1]-a[1])*(c[0]-b[0])
    halves=[]
    for seq in [pts,pts[::-1]]:
        q=[]
        for t in seq:
            while len(q)>1 and cross(q[-2],q[-1],t)<=0:q.pop()
            q.append(t)
        halves+=q[:-1]
    return np.array(halves)


def support():
    f=REPO/'docs/vendor/waveshare_wave_rover/WAVE ROVER_MODEL_STL.stl';FILES[str(f.relative_to(REPO))]=sha(f)
    assert sha(f)=='5209e68563dd90b7a2ab49c4cc961cfb6be2b171147d8334ecc2f2ecb8f75340'
    mesh=trimesh.load_mesh(f,process=False);v=mesh.vertices;world=np.c_[v[:,1]-22.641541,-v[:,0],v[:,2]-52.7359]
    # 坐标变换沿用当前装配来源，不将厂家原始轴向直接当车头方向。
    z=world[:,2].min();points=np.unique(world[abs(world[:,2]-z)<1e-8,:2],axis=0);poly=hull(points);planes=[]
    for a,b in zip(poly,np.roll(poly,-1,axis=0)):
        edge=b-a;n=np.array([edge[1],-edge[0]]);n/=np.linalg.norm(n);planes.append({'n':n.tolist(),'c':float(n@a)})
    assert len(poly)==4 and abs(z+88.52225025024414)<1e-8
    # 低于截平面的投影加入跨边插值，避免仅挑顶点漏掉轮齿斜面。
    near=world[mesh.faces];near=near[near[:,:,2].min(axis=1)<=z+2+1e-8]
    edges=near[:,[[0,1],[1,2],[2,0]],:].reshape(-1,2,3);sensitivity=[]
    for delta in [0,.05,.5,1,2]:
        cut=z+delta;verts=near.reshape(-1,3);q=verts[verts[:,2]<=cut+1e-8,:2]
        dz=edges[:,1,2]-edges[:,0,2]
        crossing=(abs(dz)>1e-12)&(edges[:,:,2].min(axis=1)<=cut)&(edges[:,:,2].max(axis=1)>=cut)
        e=edges[crossing];t=(cut-e[:,0,2])/(e[:,1,2]-e[:,0,2]);q=np.vstack([q,(e[:,0]+t[:,None]*(e[:,1]-e[:,0]))[:,:2]])
        outline=hull(q)
        # 高度阈值只作刚性几何敏感性，不等同实际橡胶压缩量或足迹。
        sensitivity.append({'height_above_min_mm':delta,'bounds_xy_mm':[outline.min(axis=0).tolist(),outline.max(axis=0).tolist()],'clipped_projection_hull_mm':outline.tolist()})
    return {'vendor_lowest_points_mm':poly.tolist(),'planes':planes,'floor_z_mm':float(z),'clipped_near_bottom_sensitivity':sensitivity,'actual_support_polygon':None,'status':'candidate rigid CAD points only; tire compression/ground/actual footprint unknown'}


def stability(planes,base_cg=None,base_mass=.7,payload=(.5,[-15,0,102]),extras=()):
    # 缺失CG绝不默认为零；即使代入数值也只返回条件代数余量。
    if base_cg is None:return {'status':'unknown','reason':'current as-built base mass/CG and actual tire contact not measured'}
    masses=[(base_mass,np.array(base_cg)),(payload[0],np.array(payload[1]))]+[(m,np.array(c)) for m,c in extras]
    # 附件按各自质量和位置相加，执行器反力不能在这里重复出现。
    values=[];total=sum(m for m,c in masses)
    for plane in planes:
        # 单位边法向使总重相除后得到重心到该斜边的真实投影距离。
        n=np.array(plane['n']);c=plane['c'];moment=G/1000*sum(m*(c-n@p[:2]) for m,p in masses)
        values.append({'n':plane['n'],'c':c,'restoring_Nm':float(moment),'combined_CG_distance_mm':float(moment*1000/G/total),'classification':'neutral' if abs(moment)<1e-9 else ('conditional_positive' if moment>0 else 'conditional_negative')})
    return {'status':'conditional_algebra_only_not_hardware_certified','margins':values}


def main():
    # 原始几何和采购表哈希在本审查末尾再次绑定，图纸保持不变。
    for n in ['simple_dump.scad','drive_v4.scad','bom.json','fasteners.scad']:
        f=ROOT/n;FILES[str(f.relative_to(REPO))]=sha(f)
    source=(ROOT/'simple_dump.scad').read_text(encoding='utf-8');assert 'mount_floor=1.6;' in source and 'pillar_height=50;' in source
    # 旧复用件只做过Z归零，XY保持原心；新件才整体XYZ归零。
    assert np.allclose(DRIVER['screw'].bounds[0,:2],-DRIVER['screw'].extents[:2]/2,atol=1e-5)
    assert np.allclose(DRIVER['washer'].bounds[0,:2],[-6,-6],atol=1e-5)
    assert np.allclose(DRIVER['washer'].center_mass,[0,0,.25],atol=1e-5)
    cg0=installed(0);cg40=installed(40);bucket=FIXED['bucket'].center_mass
    pad_rays=[ray_axis(FIXED['base'],2,[29+dx,43+dy,0]) for dx,dy in [(2.2,0),(-2.2,0),(0,2.2),(0,-2.2)]]
    assert all(np.allclose(v,[50,51.6],atol=1e-4) for v in pad_rays),pad_rays
    assert ray_axis(FIXED['base'],2,[29,43,0])==[]
    rear_ray=[v for v in ray_axis(FIXED['base'],1,[-102.3,0,87.21]) if v>95]
    moving_ray=[v for v in ray_axis(FIXED['bucket'],1,[-102.3,0,87.21]) if v>88]
    upper=DRIVER['upper_shell'].copy();matrix=np.array([[1,0,0,-21.6],[0,0,1,0],[0,-1,0,74.8],[0,0,0,1]]);upper.apply_transform(matrix)
    well_ray=ray_axis(upper,0,[0,7,28.1]);core_ray=ray_axis(upper,0,[0,3,28.1])
    actual_small_sections={'mount_pad_vertical_rays_world_z_mm':pad_rays,'mount_bore_control_empty':True,'rear_fixed_counterbore_y_mm':rear_ray,'rear_moving_nut_recess_y_mm':moving_ray,'shell_tool_region_x_intersections_mm':well_ray,'shell_mid_core_x_intersections_mm':core_ray,'shell_outer_tool_region_radial_wall_mm':well_ray[1]-well_ray[0],'shell_mid_core_radial_wall_mm':core_ray[1]-core_ray[0]}
    assert abs((rear_ray[1]-rear_ray[0])-5.4)<.001 and abs((moving_ray[1]-moving_ray[0])-5.7)<.001
    assert abs((well_ray[1]-well_ray[0])-1.1)<.001 and abs((core_ray[1]-core_ray[0])-3.1)<.001
    assert np.allclose(bucket,[-12.416069463,.000927274,101.490989891],atol=1e-5)
    sections={
      'two_rear_longitudinal_rails':section(FIXED['base'],0,-70.25),
      'lower_clevis_root_plus':section(FIXED['base'],2,64.1,lambda v:6<v[:,1].mean()<11 and -55<v[:,0].mean()<-35),
      'rear_fixed_ear_root_plus':section(FIXED['base'],2,61.5,lambda v:95<v[:,1].mean()<103),
      'side_frame_vertical_leg':section(FIXED['side_frame_right'],2,36.2,lambda v:v[:,0].mean()<-20),
      'side_frame_overhang_flange':section(FIXED['side_frame_right'],1,60.1,lambda v:v[:,0].mean()<-15)}
    # 上平耳应是一条二十乘四矩形环，扎带耳不能混入抗弯惯性矩。
    assert sections['side_frame_overhang_flange']['loops']==1 and abs(sections['side_frame_overhang_flange']['area_mm2']-80)<1e-3
    rectangle=polygon_terms(np.array([[0.,0.],[16,0],[16,10],[0,10]]));assert abs(rectangle[0]-160)<1e-8
    assert abs(rectangle[4]-rectangle[2]**2/rectangle[0]-160*100/12)<1e-8
    cases={'center':[90,0,15],'front_bound':[180,0,15],'front_side':[180,82,15],'rear_high':[0,0,55],'rear_high_side':[0,82,55]}
    results={name:[solve(a,point) for a in range(41)] for name,point in cases.items()}
    # 最大绝对轴力只选出一个参考工况，不声称各截面应力都在此最大。
    worst=max((row for rows in results.values() for row in rows),key=lambda r:abs(r['signed_axial_required_N']))
    assert results['rear_high'][-1]['signed_axial_required_N']<0
    assert results['front_side'][0]['on_bucket_rear_minus_N'][2]<0
    # 力学正反例：载荷加倍、错误各半、错误外加推力都必须被辨别。
    one=solve(0,cases['front_side']);two=solve(0,cases['front_side'],mass=1.)
    assert np.allclose(np.array(one['on_frame_A_N'])*2,two['on_frame_A_N'])
    wrong_roll_residual=.5*G*82;assert wrong_roll_residual>400
    # 把五十余牛顿内反力当额外外力，会破坏已核对的整车平衡。
    wrong_external=np.array(one['frame_net_force_N'])+np.array(one['on_frame_A_N']);assert np.linalg.norm(wrong_external-[0,0,-.5*G])>50
    # 两个部件自重以单位质量给增量，不凭STL体积猜千克。
    unit_effects={'bucket_per_kg':solve(0,cases['front_bound'],mass=0,bin_mass=1.),'drive_per_kg_one_explicit_joint_couple_scenario':solve(0,cases['front_bound'],mass=0,drive_mass=1.)}
    loads=[]
    for label in ['center','front_bound','front_side','rear_high_side']:
        for a in [0,40]:
            row=results[label][a];loads.append({'case':label,'angle':a,'columns':columns(row['payload_world_mm'])})
    # 局部名义应力只用满实体截面，真实壁/填充/层向/应力集中均未知。
    fb=np.array(worst['on_frame_rear_plus_N'])+np.array(worst['on_frame_rear_minus_N']);sec=sections['two_rear_longitudinal_rails'];q=np.array([-70.25,sec['centroid_plane_mm'][0],sec['centroid_plane_mm'][1]])
    moment=np.cross(P-q,fb);rail_stress=abs(fb[0])/sec['area_mm2']+abs(moment[1])/sec['S_second_coordinate_min_mm3']
    ear=sections['lower_clevis_root_plus'];eq=np.array([ear['centroid_plane_mm'][0],ear['centroid_plane_mm'][1],64.1]);f=np.array(worst['on_frame_A_N'])/2;ear_pin=A+np.array([0,ear['centroid_plane_mm'][1],0]);em=np.cross(ear_pin-eq,f)
    ear_stress=abs(f[2])/ear['area_mm2']+abs(em[1])/ear['S_first_coordinate_min_mm3']
    rear_section=sections['rear_fixed_ear_root_plus'];rq=np.array([rear_section['centroid_plane_mm'][0],99.,61.5]);rear_force=np.array(worst['on_frame_rear_plus_N']);rear_pin=P+np.array([0,99.,0]);rear_moment=np.cross(rear_pin-rq,rear_force)
    rear_stress=abs(rear_force[2])/rear_section['area_mm2']+abs(rear_moment[1])/rear_section['S_first_coordinate_min_mm3']
    lap_eccentric=np.cross(np.array([0,-7.,0]),rear_force)
    # 单搭接横向偏心带来的力偶单列，不能混进单平面正应力伪装等效值。
    # 实际侧框节点外张，但连接路线是平耳、竖板和夹环，不是实心直斜杆。
    low=np.array([-29,43,27]);high=np.array([-29,69,48]);direction=(high-low)/np.linalg.norm(high-low)
    midpoint=(low+high)/2;_,distance,_=trimesh.proximity.closest_point_naive(FIXED['side_frame_right'],[midpoint])
    sp=support();planes=sp['planes'];assert stability(planes)['status']=='unknown'
    front=max(planes,key=lambda p:p['n'][0]);rear=min(planes,key=lambda p:p['n'][0]);rearpoint=results['rear_high_side'][-1]['payload_world_mm']
    thresholds={}
    for name,plane,point in [('front_transport',front,results['front_bound'][0]['payload_world_mm']),('rear_high_40',rear,rearpoint)]:
        # 只在固定部分侧向质心为零且无附件的显式假设下解X阈值。
        n=np.array(plane['n']);c=plane['c'];limit=(c+.5/.7*(c-n@np.array(point)[:2]))/n[0]
        thresholds[name]={'base_x_threshold_at_y0_mm':float(limit),'normal':plane['n'],'inequality':'base_x<=threshold' if n[0]>0 else 'base_x>=threshold','other_masses_assumed_kg':0,'status':'conditional .7kg fixed + .5 payload only; not current measured CG'}
    # 质量扫描是显式输入场景，不是由百分之二十填充估重。
    scenarios=[];baseline=np.r_[np.mean(sp['vendor_lowest_points_mm'],axis=0),0]
    for mass in [0,.25,.5,1.]:
        scenarios.append({'hypothetical_printed_mass_kg':mass,'printed_CG_assumption':'uniform CAD volume centroid; actual slicer weights differ','base_CG_assumption_mm':baseline.tolist(),'margins':stability(planes,baseline,payload=(.5,rearpoint),extras=[(mass,cg40['uniform_volume_geometric_cg_mm'])])})
    critical=np.array([thresholds['rear_high_40']['base_x_threshold_at_y0_mm'],0,0]);neutral=stability(planes,critical,payload=(.5,rearpoint));assert any(m['classification']=='neutral' for m in neutral['margins'])
    # 输出绑定脚本本身的字节，报告无法沿用更早实现而悄悄声称最新。
    report={'status':'review_complete; structural_capacity_and_real_stability_unknown','inputs_sha256':FILES,'script_sha256':sha(Path(__file__)),
      'geometry_weights':{'angle0':cg0,'angle40':cg40,'actual_print_mass':None,'note':'uniform volume CG only; no .2 infill mass conversion'},
      'sections':sections,'suspended_or_just_lifted_cases':results,'worst_cargo_only':worst,
      'seated_neutral_preload_examples':[seated(p,stop_x=x) for p in [cases['center'],cases['front_bound']] for x in [30,36,42]],
      'unknown_selfweight_unit_effects':unit_effects,'column_scenarios':loads,
      'nominal_solid_stress_demands':{'rail_cut':{'force_N':fb.tolist(),'moment_Nmm':moment.tolist(),'axial_plus_bending_normal_stress_MPa':float(rail_stress),'not_von_mises_or_allowable':True},'lower_clevis_root_per_ear':{'force_N':f.tolist(),'moment_Nmm':em.tolist(),'axial_plus_bending_normal_stress_MPa':float(ear_stress),'force_application_mm':ear_pin.tolist(),'not_von_mises_or_allowable':True},'rear_fixed_ear_root_per_ear':{'force_N':rear_force.tolist(),'moment_Nmm':rear_moment.tolist(),'axial_plus_bending_normal_stress_MPa':float(rear_stress),'not_von_mises_or_allowable':True},'rear_lap_joint_centroid_offset_mm':7,'rear_lap_equivalent_bending_couple_Nmm':lap_eccentric.tolist(),'yield_allowable_MPa':None,'E_MPa':None,'factor_of_safety':None,'status':'required nominal full-solid demand; excludes sliced porosity/layer/bearing/stress concentration'},
      'actual_small_sections':actual_small_sections,'roll_share_sensitivity':[solve(0,cases['front_side'],roll_fraction=f) for f in [0,.5,1]],'connections':{'short_stud_budget_mm':{'floor':1.6,'washer_max':.55,'nut_max':2.,'extra_pitch':.45,'required':4.6,'user_approximate':5.,'nominal_reserve':.4,'actual_thread_length':None},'rear_fixed_ear_mm':{'thickness':6,'local_counterbore':.6,'remaining_at_head':5.4,'root_not_reduced':True},'rear_moving_ear_mm':{'thickness':6,'nut_local_recess':.3,'remaining_at_nut':5.7},'lower_upper_clevis_ear_thickness_mm':4,'nominal_drive_pin_bearing_MPa_at_worst_per_ear':float(np.linalg.norm(f)/(3*4)),'nominal_rear_fixed_pin_bearing_MPa':float(np.linalg.norm(rear_force)/(3*5.4)),'nominal_rear_moving_pin_bearing_MPa':float(np.linalg.norm(rear_force)/(3*5.7)),'shell_tool_well_wall_nominal_mm':4.8-7.4/2,'shell_nut_well_wall_nominal_mm':4.8-5.8/(2*np.cos(np.pi/6)),'PCB_top_service_clearance_mm':6,'actual_PETG_preload_friction_E_strength':None},
      'brace_geometry':{'lower_node_mm':low.tolist(),'upper_bolt_node_mm':high.tolist(),'node_direction_cosines':direction.tolist(),'node_line_midpoint_to_actual_material_mm':float(distance[0]),'in_plane_diagonal_vector_mm':[58,0,20],'status':'3D offset closed path; Y load uses flange/plate bending and clamp, not a continuous YZ diagonal'},
      'candidate_support':sp,'conditional_CG_thresholds':thresholds,'hypothetical_mass_scenarios':scenarios,
      'checks':{'force_and_moment_balanced':True,'load_doubling_linear':True,'wrong_equal_side_reaction_roll_residual_Nmm':wrong_roll_residual,'wrong_extra_external_actuator_force_detected':True,'unknown_CG_remains_unknown':True,'critical_CG_is_neutral_not_pass':True},
      'unknowns':['actual PETG and print section/layer properties','actual bin/drive/accessory masses','post profile/material/height/preload/friction','real contact patch and as-built CG','stall/impact/control limit forces','real roll load share and joint wear/loosening']}
    OUT.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print('PASS statics consistency/negative controls; geometry sections/CG extracted; capacity=unknown, real stability=unknown')
    print(json.dumps({'worst_axial_N':worst['signed_axial_required_N'],'rail_nominal_MPa':rail_stress,'lower_ear_nominal_MPa':ear_stress,'sections':sections,'printed_geometry0':cg0['uniform_volume_geometric_cg_mm'],'printed_geometry40':cg40['uniform_volume_geometric_cg_mm'],'thresholds':thresholds},ensure_ascii=False))


if __name__=='__main__':main()
