"""Exact rectilinear square-body routes; no pixel/grid snapping or 3D rendering."""
import heapq,math
from collections import deque
import numpy as np

EPS=1e-7
METHOD='exact orthogonal critical-coordinate graph; whole square and continuous segments'

def geometry_signature(footprint,obstacles,width):
 return (float(width),tuple(tuple(b) for b in footprint),tuple(sorted((n,tuple(b)) for n,b in obstacles.items())))

def outside_rectangles(footprint):
 """Tile the complement of a rectangle union within its bounding rectangle."""
 xs=sorted({v for x,y,w,h in footprint for v in (x,x+w)})
 ymin=min(b[1] for b in footprint);ymax=max(b[1]+b[3] for b in footprint)
 outside=[]
 for left,right in zip(xs,xs[1:]):
  mid=(left+right)/2;intervals=sorted((y,y+h) for x,y,w,h in footprint if x<=mid<=x+w)
  at=ymin
  for low,high in intervals:
   if low>at:outside.append([left,at,right-left,low-at])
   at=max(at,high)
  if at<ymax:outside.append([left,at,right-left,ymax-at])
 return outside

def center_domain(end,target,width):
 if target is None:return [end[0],end[0],end[1],end[1]]
 x,y,w,h=target;r=width/2
 return [x+r,x+w-r,y+r,y+h-r]

def _critical(values):
 return np.array(sorted(set(float(q) for q in values)),dtype=float)

class RouteContext:
 """Reusable per state/body width. Edge capacities inspect entire swept rectangles."""
 def __init__(self,footprint,obstacles,width,points=(),targets=()):
  self.footprint=footprint;self.obstacles=obstacles;self.width=width;self.r=width/2
  self.signature=geometry_signature(footprint,obstacles,width)
  self.target_domains={tuple(center_domain(end,target,width)) for end,target in targets}
  r=self.r;self.blockers=list(obstacles.values())+outside_rectangles(footprint)
  xmin=min(b[0] for b in footprint);xmax=max(b[0]+b[2] for b in footprint)
  ymin=min(b[1] for b in footprint);ymax=max(b[1]+b[3] for b in footprint)
  self.bounds=(xmin,xmax,ymin,ymax)
  xv=[xmin+r,xmax-r];yv=[ymin+r,ymax-r]
  for x,y,w,h in list(footprint)+list(obstacles.values())+self.blockers:
   xv.extend([x-r,x+r,x+w-r,x+w+r]);yv.extend([y-r,y+r,y+h-r,y+h+r])
  for x,y in points:xv.append(x);yv.append(y)
  for end,target in targets:
   a,b,c,d=center_domain(end,target,width)
   if a<=b and c<=d:xv.extend([a,b,(a+b)/2]);yv.extend([c,d,(c+d)/2])
  self.xs=_critical(v for v in xv if xmin+r-EPS<=v<=xmax-r+EPS)
  self.ys=_critical(v for v in yv if ymin+r-EPS<=v<=ymax-r+EPS)
  self.xindex={x:i for i,x in enumerate(self.xs)};self.yindex={y:i for i,y in enumerate(self.ys)}
  xx,yy=np.meshgrid(self.xs,self.ys)
  capacity=np.minimum.reduce([xx-xmin,xmax-xx,yy-ymin,ymax-yy])
  for x,y,w,h in self.blockers:
   dx=np.maximum(np.maximum(x-xx,xx-x-w),0.)
   dy=np.maximum(np.maximum(y-yy,yy-y-h),0.)
   capacity=np.minimum(capacity,np.maximum(dx,dy))
  self.node_capacity=capacity-r;self.free=self.node_capacity>=-EPS
  # Adjacent free endpoints alone are insufficient: a thin obstacle can lie between.
  lo=xx[:,:-1];hi=xx[:,1:];axis=yy[:,:-1]
  hc=np.minimum.reduce([lo-xmin,xmax-hi,axis-ymin,ymax-axis])
  vlo=yy[:-1,:];vhi=yy[1:,:];vaxis=xx[:-1,:]
  vc=np.minimum.reduce([vaxis-xmin,xmax-vaxis,vlo-ymin,ymax-vhi])
  for x,y,w,h in self.blockers:
   dx=np.maximum(np.maximum(x-hi,lo-x-w),0.)
   dy=np.maximum(np.maximum(y-axis,axis-y-h),0.)
   hc=np.minimum(hc,np.maximum(dx,dy))
   dx=np.maximum(np.maximum(x-vaxis,vaxis-x-w),0.)
   dy=np.maximum(np.maximum(y-vhi,vlo-y-h),0.)
   vc=np.minimum(vc,np.maximum(dx,dy))
  self.horizontal=hc-r;self.vertical=vc-r
  self._trees={}
  self._target_components={}

 def target_reachable(self,start,end,target=None):
  """Exact graph connectivity to any legal target, cached across holding points."""
  domain=tuple(center_domain(end,target,self.width));a,b,c,d=domain
  if domain not in self._target_components:
   xx,yy=np.meshgrid(self.xs,self.ys)
   reached=self.free&(xx>=a-EPS)&(xx<=b+EPS)&(yy>=c-EPS)&(yy<=d+EPS)
   queue=deque(zip(*reached.nonzero()));ny,nx=self.free.shape
   while queue:
    iy,ix=queue.popleft()
    for jy,jx,edge in ((iy,ix+1,self.horizontal[iy,ix] if ix+1<nx else -1),(iy,ix-1,self.horizontal[iy,ix-1] if ix else -1),(iy+1,ix,self.vertical[iy,ix] if iy+1<ny else -1),(iy-1,ix,self.vertical[iy-1,ix] if iy else -1)):
     if edge>=-EPS and not reached[jy,jx] and self.free[jy,jx]:reached[jy,jx]=True;queue.append((jy,jx))
   self._target_components[domain]=reached
  ix=self.xindex.get(start[0]);iy=self.yindex.get(start[1])
  return ix is not None and iy is not None and bool(self._target_components[domain][iy,ix])

 def _tree(self,s):
  """Reuse one complete widest-path tree for routes with the same exact start."""
  if s in self._trees:return self._trees[s]
  ny,nx=self.free.shape;iy,ix=divmod(s,nx)
  initial=max(0.,float(self.node_capacity[iy,ix]));queue=[(-initial,0.,s)]
  best={s:(initial,0.)};previous={s:None}
  while queue:
   neg,length,u=heapq.heappop(queue);clear=-neg
   if best[u]!=(clear,length):continue
   uy,ux=divmod(u,nx);neighbors=[]
   if ux+1<nx:neighbors.append((u+1,self.horizontal[uy,ux],self.xs[ux+1]-self.xs[ux]))
   if uy+1<ny:neighbors.append((u+nx,self.vertical[uy,ux],self.ys[uy+1]-self.ys[uy]))
   if ux:neighbors.append((u-1,self.horizontal[uy,ux-1],self.xs[ux]-self.xs[ux-1]))
   if uy:neighbors.append((u-nx,self.vertical[uy-1,ux],self.ys[uy]-self.ys[uy-1]))
   for v,edge,travel in neighbors:
    vy,vx=divmod(v,nx)
    if edge<-EPS or not self.free[vy,vx]:continue
    cap=min(clear,max(0.,float(edge)),max(0.,float(self.node_capacity[vy,vx])));dist=length+float(travel)
    old=best.get(v,(-1.,math.inf))
    if cap>old[0]+EPS or abs(cap-old[0])<=EPS and dist<old[1]-EPS:
     best[v]=(cap,dist);previous[v]=u;heapq.heappush(queue,(-cap,dist,v))
  self._trees[s]=(best,previous)
  return best,previous

 def contains_query(self,start,end,target):
  a,b,c,d=center_domain(end,target,self.width)
  return start[0] in self.xindex and start[1] in self.yindex and (tuple((a,b,c,d)) in self.target_domains or all(v in index for v,index in [(a,self.xindex),(b,self.xindex),(c,self.yindex),(d,self.yindex)]))

 def route(self,start,end,target=None):
  domain=center_domain(end,target,self.width);a,b,c,d=domain
  result={'reachable':False,'path':[],'status':'尚未判定','failure_kind':'undetermined','standing_feasible':None,'result_class':'undetermined','method':METHOD,'margins':{'target_reserve_mm':min(b-a,d-c)/2 if target else None,'path_clearance_mm':None},'target_center_domain':domain}
  if a>b+EPS or c>d+EPS:
   result.update(status='站位不足：目标区不能容纳完整方形包络',failure_kind='standing_insufficient',standing_feasible=False,result_class='blocked');return result
  xx,yy=np.meshgrid(self.xs,self.ys)
  targets=self.free&(xx>=a-EPS)&(xx<=b+EPS)&(yy>=c-EPS)&(yy<=d+EPS)
  result['standing_feasible']=bool(targets.any())
  if not result['standing_feasible']:
   result.update(status='站位不足：合法目标中心域被实体或边界完全占用',failure_kind='standing_insufficient',result_class='blocked');return result
  ix=self.xindex.get(start[0]);iy=self.yindex.get(start[1])
  if ix is None or iy is None or not self.free[iy,ix]:
   result.update(status='起点受阻：完整人体包络碰撞或越界',failure_kind='start_blocked',result_class='blocked');return result
  ny,nx=self.free.shape;s=iy*nx+ix
  # Widest path on this exact graph, then minimum travel length; capacities are
  # measured physical lower bounds for the emitted path, not a continuous optimum.
  best,previous=self._tree(s);goal=None;goal_score=(-1.,math.inf)
  for uy,ux in zip(*targets.nonzero()):
   u=int(uy)*nx+int(ux)
   if u not in best:continue
   clear,length=best[u]
   spare=min(self.xs[ux]-a,b-self.xs[ux],self.ys[uy]-c,d-self.ys[uy]) if target else clear
   score=(min(clear,max(0.,float(spare))),length)
   if score[0]>goal_score[0]+EPS or abs(score[0]-goal_score[0])<=EPS and score[1]<goal_score[1]:goal=u;goal_score=score
  if goal is None:
   result.update(status='路线受阻：目标可站立，但完整包络无法沿连续正交路径到达',failure_kind='route_blocked',result_class='blocked');return result
  path=[];u=goal
  while u is not None:
   py,px=divmod(u,nx);path.append([float(self.xs[px]),float(self.ys[py])]);u=previous[u]
  path.reverse();simple=[]
  for point in path:
   if len(simple)>=2 and ((simple[-2][0]==simple[-1][0]==point[0]) or (simple[-2][1]==simple[-1][1]==point[1])):simple[-1]=point
   else:simple.append(point)
  result.update(reachable=True,path=simple,status='完整方形包络沿连续正交路径可达；门全开，操作流程另查',failure_kind=None,result_class='standing')
  result['margins']['path_clearance_mm']=round(max(0.,goal_score[0]),4)
  result['margins']['reserve_method']='emitted path conservative extra radius, including target fit; graph widest path, not a continuous-space maximum'
  return result

def solve(footprint,obstacles,width,start,end,target_box=None,context=None):
 if not math.isfinite(width) or width<=0:raise ValueError('人体包络必须为有限正数')
 domain=center_domain(end,target_box,width)
 if domain[0]>domain[1]+EPS or domain[2]>domain[3]+EPS:
  return {'reachable':False,'path':[],'status':'站位不足：目标区不能容纳完整方形包络','failure_kind':'standing_insufficient','standing_feasible':False,'result_class':'blocked','method':METHOD,'margins':{'target_reserve_mm':min(domain[1]-domain[0],domain[3]-domain[2])/2,'path_clearance_mm':None},'target_center_domain':domain}
 if context is None or context.signature!=geometry_signature(footprint,obstacles,width) or not context.contains_query(start,end,target_box):context=RouteContext(footprint,obstacles,width,points=[start,end],targets=[(end,target_box)])
 return context.route(start,end,target_box)
