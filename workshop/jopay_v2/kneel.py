# the ankle in a kneel, added to the shared motion code (switch K.ank in the json of the hero; without it nothing changes). python3 kneel.py [core.js in] [core.js out]
import sys
p=sys.argv[2] if len(sys.argv)>2 else 'site/core.js';s=open(sys.argv[1] if len(sys.argv)>1 else 'core0.js').read()      # core0.js is the shared file, untouched
a="  leg(q,g){this.rl=!!g.Q;";assert s.count(a)==1
s=s.replace(a,"""  // the ankle is a hinge: up to K.ank[0] degrees bent up, K.ank[1] pointed, hardly any turn. With the knee low the shin lies flat, a sole flat on the floor would fold it to 90.
  // So the heel lifts round the ball of the foot until the ankle is inside its range, the toes stay flat on the floor and bend at their own joint, and the foot turns in line with the shin
  ankle(q){const s=mv(tr(this.R['foot_'+q]),nz(sub(this.P['calf_'+q],this.P['foot_'+q]))),r=nz(sub(this.h('calf_'+q),this.h('foot_'+q)));return[(Math.atan2(-s[1],s[2])-Math.atan2(-r[1],r[2]))/D2,(Math.asin(cl(s[0],-1,1))-Math.asin(cl(r[0],-1,1)))/D2]}
  leg(q,g){const A=this.K&&this.K.ank;this.leg0(q,g);if(!A)return;const M=(this.kq=this.kq||{})[q]=this.kq[q]||{s:[0,0],b:g.ball.slice()},gz=g.gz||0,dt=this.dt||1/60,mv_=Math.hypot(g.ball[0]-M.b[0],g.ball[1]-M.b[1]),down=mv_<.3&&g.ball[2]-gz<.5;M.b=g.ball.slice();
    // only a slow body kneels. In a run or a slide the knee is low for a few frames too: there the foot stays as it was
    {const h=this.P.pelvis,b=M.h||h;const v=Math.hypot(h[0]-b[0],h[1]-b[1])/dt;M.h=h.slice();const t=1-sm((v-110)/90);M.v=M.v===undefined?t:M.v+(t-M.v)*(1-Math.exp(-dt*(t<M.v?25:9)))}
    if(g.Q||g.air>0){const k=Math.exp(-dt*20);M.s=M.s.map(v=>v*k);return}
    const K0=this.P['calf_'+q].slice(),F0=this.P['foot_'+q].slice(),w=sm((A[2]-(K0[2]-gz))/A[3])*M.v;let D=[0,0];const a0=this.ankle(q);
    // where the foot has to stand so that the knee stays in its place on the floor and the ankle is at its limit
    if(w>0&&a0[0]>A[0]){const hf=this.h('foot_'+q),hb=this.h('ball_'+q),d0=sub(hf,hb),h=nz([F0[0]-K0[0],F0[1]-K0[1],0]),l2=this.l2[q],Rz=RZ(g.yaw),at=p=>{const Rf=mm(Rz,RX(p)),d=mv(Rf,d0),z=gz+(g.ball[2]-gz)+hb[2]+d[2]-K0[2],r=Math.sqrt(Math.max(l2*l2-z*z,1)),n=add(mul(h,r),[0,0,z]),s=mv(tr(Rf),nz(mul(n,-1))),q0=nz(sub(this.h('calf_'+q),hf));return[(Math.atan2(-s[1],s[2])-Math.atan2(-q0[1],q0[2]))/D2,add(K0,sub(n,d))]};
      let l=g.pit,u=g.pit+A[5];for(let i=0;i<9;i++){const m=(l+u)/2;if(at(m)[0]>A[0])l=m;else u=m}const b=at((l+u)/2)[1];const ws=sm((13-K0[2]+gz)/7)*M.v;D=[(b[0]-g.ball[0])*ws,(b[1]-g.ball[1])*ws];const n=Math.hypot(...D);if(n>A[6])D=D.map(v=>v*A[6]/n)}
    // a foot that stands does not slide back: it keeps the place it took until the next step
    const n0=Math.hypot(...M.s),n1=Math.hypot(...D);if(!down||n1>n0){const k=1-Math.exp(-dt*(down?14:22));M.s=M.s.map((v,i)=>v+(D[i]-v)*k)}
    const G=Math.hypot(...M.s)>.03?Object.assign({},g,{ball:[g.ball[0]+M.s[0],g.ball[1]+M.s[1],g.ball[2]]}):g,kp=this.kp[q],pt=g.pit,ov=this.ov[q],go=(p,y)=>{this.kp[q]=kp;this.leg0(q,Object.assign({},G,{pit:p,yaw:y,pl:false,tk:w}))};
    if(G!==g){this.kp[q]=kp;this.leg0(q,Object.assign({},G))}if(w<=0)return;const a=this.ankle(q),o=a[0]>A[0]?1:a[0]<-A[1]?-1:0;if(!o)return;
    const c=this.P['calf_'+q],f=this.P['foot_'+q],hd=Math.atan2(c[0]-f[0],-(c[1]-f[1]))/D2;let dy=((hd-g.yaw+540)%360)-180;dy=o>0?Math.sign(dy)*Math.min(Math.max(Math.abs(dy)-A[4],0),30):0;const y1=g.yaw+dy*w*sm((a[0]-A[0])/15);
    let l=pt,h=pt+o*A[5];const L=o>0?A[0]:-A[1];for(let i=0;i<7;i++){const m=(l+h)/2;go(m,y1);if((this.ankle(q)[0]-L)*o>0)l=m;else h=m}
    go(mix(pt,(l+h)/2,w),y1);this.ov[q]=ov}
  leg0(q,g){this.rl=!!g.Q;""")
b="mix(Math.max(g.pit-50,0),";assert s.count(b)==1
s=s.replace(b,"mix(Math.max(g.pit-50-20*(g.tk||0),0),")
open(p,'w').write(s)
