# blender: the head of the original (piece 4) back to quads
import bpy,numpy as np,json,scipy.sparse as sp
from scipy.sparse.csgraph import connected_components as cc
import bmesh
Z=np.load('old/hero.npz');s=json.load(open('old/site/hero.json'))['S'];v=(Z['v0']-[0,0,Z['v0'][:,2].min()])*s;T=Z['lv0'][Z['T0']]
u,iv=np.unique(np.round(v,3),axis=0,return_inverse=True);iv=iv.ravel();t=iv[T];g=sp.coo_matrix((np.ones(3*len(t)),(t.ravel(),np.roll(t,1,1).ravel())),(len(u),)*2);k,l=cc(g,directed=False)
np.savez('comp0.npz',u=u,t=t,l=l)
c=l==4;m=np.full(len(u),-1);m[c]=np.arange(c.sum());V=u[c];F=m[t[l[t[:,0]]==4]]
me=bpy.data.meshes.new('h');me.from_pydata(V.tolist(),[],F.tolist());bm=bmesh.new();bm.from_mesh(me)
bmesh.ops.join_triangles(bm,faces=bm.faces,angle_face_threshold=1.2,angle_shape_threshold=1.2,topology_influence=2.0)
bm.verts.ensure_lookup_table();F=[[x.index for x in f.verts] for f in bm.faces];print('faces',len(F),'quads',sum(len(f)==4 for f in F),'open edges',sum(len(e.link_faces)==1 for e in bm.edges),'odd',sum(len(e.link_faces)>2 for e in bm.edges))
np.savez('hq.npz',V=V,F=np.array([f+[-1]*(4-len(f)) for f in F]))
