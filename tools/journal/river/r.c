#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
typedef struct{float x,y,z;}V; static V v(float a,float b,float c){V r={a,b,c};return r;} static V add(V a,V b){return v(a.x+b.x,a.y+b.y,a.z+b.z);} static V mul(V a,float k){return v(a.x*k,a.y*k,a.z*k);} static float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;} static V nrm(V a){return mul(a,1/sqrtf(dot(a,a)));} static V cross(V a,V b){return v(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);} static V mixv(V a,V b,float k){return add(mul(a,1-k),mul(b,k));}
static int GW,GH; static float P,*G,*E,*S,*B,*A; static float VE=1;
static float cl(float a,float l,float h){return a<l?l:a>h?h:a;} static float ss(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);}
static float at(float*F,float x,float y){x=cl(x/P,0,GW-1.01f);y=cl(y/P,0,GH-1.01f);int i=x,j=y;float a=x-i,b=y-j;float*q=F+(size_t)j*GW+i;return (q[0]*(1-a)+q[1]*a)*(1-b)+(q[GW]*(1-a)+q[GW+1]*a)*b;}
static float h(float x,float y){return (at(G,x,y)-1330)*VE;}
static float hs(int x,int y,int z){unsigned n=x*374761393u+y*668265263u+z*2147483647u;n=(n^(n>>13))*1274126177u;return ((n^(n>>16))&0xffffff)/16777215.f;}
static float ns(float x,float y,float z){int i=floorf(x),j=floorf(y),k=floorf(z);float a=x-i,b=y-j,c=z-k;a=a*a*(3-2*a);b=b*b*(3-2*b);c=c*c*(3-2*c);float r=0;for(int q=0;q<8;q++)r+=hs(i+(q&1),j+((q>>1)&1),k+(q>>2))*((q&1)?a:1-a)*((q>>1&1)?b:1-b)*((q>>2)?c:1-c);return r;}
static float fb(float x,float y,float z,int o){float r=0,a=.5;for(int i=0;i<o;i++){r+=a*ns(x,y,z);x*=2.03f;y*=2.03f;z*=2.03f;a*=.5f;}return r;}
static float shadow(V p,V l){float k=1;for(float t=3;t<1600;){V q=add(p,mul(l,t));if(q.z>1100*VE)break;float d=q.z-h(q.x,q.y);if(d<0)return 0;k=fminf(k,14*d/t);t+=fmaxf(2.5f,d*.45f);}return k;}
int main(int c,char**a){ /* out W H mode ve  ex ey ez tx ty tz fov  sunaz sunel  aa  roll */
 int W=atoi(a[2]),H=atoi(a[3]),mode=atoi(a[4]);VE=atof(a[5]);V eye=v(atof(a[6]),atof(a[7]),atof(a[8])),tg=v(atof(a[9]),atof(a[10]),atof(a[11]));float fov=atof(a[12]),az=atof(a[13])*M_PI/180,el=atof(a[14])*M_PI/180;int aa=atoi(a[15]);float ortho=atof(a[16]);
 GH=atoi(a[17]);GW=atoi(a[18]);P=atof(a[19]);size_t n=(size_t)GW*GH;float**fs[4]={&G,&E,&S,&B};const char*nm[4]={"G.bin","e.bin","s.bin","B.bin"};for(int i=0;i<4;i++){*fs[i]=malloc(n*4);FILE*f=fopen(nm[i],"rb");if(fread(*fs[i],4,n,f)!=n)return 1;fclose(f);}
 A=malloc(n*4);
 #pragma omp parallel for schedule(dynamic,8)
 for(int j=0;j<GH;j++)for(int i=0;i<GW;i++){float z=G[(size_t)j*GW+i],s=0;for(int k=0;k<12;k++){float dx=cosf(k*.5236f+.2f),dy=sinf(k*.5236f+.2f),m=0;for(float t=2;t<330;t*=1.32f){int x=i+dx*t,y=j+dy*t;if(x<0||y<0||x>=GW||y>=GH)break;float q=(G[(size_t)y*GW+x]-z)*VE/(t*P);if(q>m)m=q;}s+=1-m/sqrtf(1+m*m);}A[(size_t)j*GW+i]=s/12;}
 V f=nrm(add(tg,mul(eye,-1))),up=ortho>0?v(atof(a[20]),atof(a[21]),0):v(0,0,1),r=nrm(cross(f,up)),u=cross(r,f);if(1){V t=r;r=t;}
 r=mul(r,-1); /* y runs south, so the frame is left-handed */
 V L=nrm(v(sinf(az)*cosf(el),-cosf(az)*cosf(el),sinf(el)));float k=tanf(fov*M_PI/360);float*O=malloc((size_t)W*H*16);
 #pragma omp parallel for schedule(dynamic,4)
 for(int j=0;j<H;j++)for(int i=0;i<W;i++){V sum={0,0,0};float dep=0;for(int q=0;q<aa*aa;q++){float sx=((i+(q%aa+.5f)/aa)/W*2-1)*W/H,sy=1-(j+(q/aa+.5f)/aa)/H*2;V o=eye,d;if(ortho>0){d=f;o=add(eye,add(mul(r,sx*ortho),mul(u,sy*ortho)));}else d=nrm(add(f,add(mul(r,sx*k),mul(u,sy*k))));
  float t=0;int hit=0;float top=1100*VE;if(o.z>top&&d.z<0)t=(o.z-top)/-d.z;float pt=t;for(int g=0;g<900;g++){V p=add(o,mul(d,t));if(p.x<0||p.y<0||p.x>(GW-1)*P||p.y>(GH-1)*P){if(ortho<=0&&(d.z>0||t>9000))break;if(t>12000)break;if((p.x<0&&d.x<=0)||(p.y<0&&d.y<=0)||(p.x>(GW-1)*P&&d.x>=0)||(p.y>(GH-1)*P&&d.y>=0))break;pt=t;t+=8;continue;}float dd=p.z-h(p.x,p.y);if(dd<.02f){float lo=pt,hi=t;for(int b=0;b<10;b++){float m=(lo+hi)/2;V z=add(o,mul(d,m));if(z.z<h(z.x,z.y))hi=m;else lo=m;}t=hi;hit=1;break;}if(p.z>top&&d.z>0)break;pt=t;t+=fmaxf(.35f+t*.0004f,dd*(ortho>0?.75f:.32f));}
  V sky=mixv(v(.62f,.74f,.84f),v(.30f,.46f,.66f),cl(d.z*1.6f,0,1)),col=sky;
  if(hit){V p=add(o,mul(d,t));float g=ortho>0?1.6f:cl(t*.0025f,.8f,4);V N=nrm(v(h(p.x-g,p.y)-h(p.x+g,p.y),h(p.x,p.y-g)-h(p.x,p.y+g),2*g));float ao=at(A,p.x,p.y),e=at(E,p.x,p.y),sr=at(S,p.x,p.y),hr=p.z-(at(B,p.x,p.y)-1330)*VE;float fall=ortho>0?1:cl(1-t/2600,0,1);
   float sl=1-N.z,wob=fb(p.x*.012f,p.y*.012f,p.z*.01f,4);float str=fb(p.x*.004f,p.y*.004f,(p.z/VE)*.11f+wob*2.2f,4),gr=fb(p.x*.16f,p.y*.16f,p.z*.05f,3)*.6f+fb(p.x*1.1f,p.y*1.1f,p.z*.35f+wob*3,4)*.4f*(ortho>0?0:1)+(ortho>0?.2f:0),stain=fb(p.x*.10f,p.y*.10f,p.z*.006f,3);
   V rk=mixv(v(.46f,.21f,.13f),v(.78f,.47f,.32f),ss(.25f,.7f,str));rk=mixv(rk,v(.86f,.74f,.62f),ss(260*VE,520*VE,p.z)*.75f);rk=mul(rk,.74f+.55f*gr);rk=mixv(rk,v(.10f,.08f,.09f),ss(.52f,.72f,stain)*.6f*ss(.35f,.8f,sl));
   float veg=ss(.35f,.10f,sl)*ss(.44f,.62f,fb(p.x*.035f,p.y*.035f,3,4));rk=mixv(rk,v(.17f,.20f,.14f),veg*.8f);
   float nl=cl(dot(N,L),0,1),sh=nl>0?shadow(add(p,mul(N,1.2f)),L):0;V amb=mul(v(.26f,.40f,.60f),.18f+.95f*ao);V bounce=mul(v(.42f,.21f,.11f),(ortho>0?.35f:.95f)*(1-ao)*ss(0,160*VE,hr));V li=add(add(amb,bounce),mul(v(1.75f,1.32f,.90f),nl*cl(sh,0,1)));
   col=v(rk.x*li.x,rk.y*li.y,rk.z*li.z);
   if(mode==2){float iv=20*VE,z=p.z/iv,w=fabsf(z-roundf(z))*iv;float gd=sqrtf(N.x*N.x+N.y*N.y)/fmaxf(N.z,.05f);float px=ortho>0?2*ortho/H:t*2*k/H;float pw=w/fmaxf(gd,.02f)/px;float ln=1-ss(.35f,1.25f,pw);float f0=cl(p.z/(560*VE),0,1);V lc=f0<.4f?mixv(v(.20f,.40f,.66f),v(.72f,.36f,.36f),f0/.4f):mixv(v(.72f,.36f,.36f),v(.98f,.72f,.42f),(f0-.4f)/.6f);col=add(v(.030f,.040f,.075f),mul(lc,ln*.60f*cl(1.25f-gd*.16f,.16f,1)*(1-ss(90,620,e)*.93f)));}
   if(e<1.5f&&(ortho>0||N.z>.72f)){ /* the water: cold, clear, moving */
     float eps=.35f,hh[3];for(int m=0;m<3;m++){float X=p.x+(m==1)*eps,Y=p.y+(m==2)*eps;float ss_=at(S,X,Y),ee=at(E,X,Y);hh[m]=fb(X*.42f,Y*.22f,1,3)*1.0f+fb(X*1.3f,Y*.8f,7,3)*.62f+fb(X*4.2f,Y*3.f,3,2)*.17f*cl(24/(t+1),0,1);}
     float am=ortho>0?1.25f:.50f*cl(26/(t+14),.05f,1);V wn=nrm(v((hh[0]-hh[1])*am/eps*.55f,(hh[0]-hh[2])*am/eps*.55f,1));V rf=add(d,mul(wn,-2*dot(d,wn)));float fr=(ortho>0?.03f:.06f)+.94f*powf(1-cl(-dot(d,wn),0,1),ortho>0?5:3.6f);
     float dp=ss(0,-7,e)*(.55f+.75f*fb(sr*.022f,e*.12f,5,3));V deep=ortho>0?v(.010f,.085f,.125f):v(.007f,.036f,.050f),shal=ortho>0?v(.045f,.20f,.25f):v(.040f,.088f,.104f);V bodyc=mixv(shal,deep,cl(dp*1.35f,0,1));bodyc=mul(bodyc,.55f+1.1f*ao);
     V sk=mixv(v(.10f,.10f,.13f),v(.62f,.80f,.95f),cl(ao*1.5f*(.35f+.65f*rf.z),0,1));
     if(ortho<=0){rf.z=fabsf(rf.z)+.02f;rf=nrm(rf);int ht=0;V q;float t2=1.5f;for(int m=0;m<90;m++){q=add(p,mul(rf,t2));if(q.z>1000*VE||q.x<0||q.y<0||q.x>(GW-1)*P||q.y>(GH-1)*P)break;float d2=q.z-h(q.x,q.y);if(d2<0){ht=1;break;}t2+=fmaxf(1.2f,d2*.5f);}
      if(ht){float a2=at(A,q.x,q.y),hq=q.z-(at(B,q.x,q.y)-1330)*VE;sk=mul(v(.20f,.21f,.24f),.16f+1.0f*a2);sk=mixv(sk,v(.62f,.40f,.26f),ss(60,260,hq)*.55f*a2*1.6f);}else sk=mixv(v(.66f,.78f,.88f),v(.36f,.52f,.70f),cl(rf.z*1.4f,0,1));}float gl=powf(cl(rf.z*.5f+rf.y*-.35f+rf.x*.45f+.18f,0,1),ortho>0?10:6);
     V wc=add(mixv(bodyc,sk,cl(fr+(ortho>0?.05f:.02f),0,.90f)),mul(v(.55f,.78f,.90f),gl*(ortho>0?1.0f:.0f)*(.25f+ao)));
     float rif=ss(.50f,.66f,fb(sr*.013f,2,9,2)),fo=ss(.57f,.70f,fb(sr*.16f,e*.75f,p.x*.05f,4))*rif;wc=mixv(wc,mul(v(.74f,.86f,.92f),.45f+.7f*ao),fo*.75f);
     float edge=ss(1.5f,-.2f,e)*(ortho>0?1:ss(.72f,.95f,N.z));col=mixv(mul(col,ortho>0?.45f:.6f),wc,edge);}
   if(mode!=2){float mist=expf(-fmaxf(hr,0)/(26*VE))*(.35f+.9f*fb(p.x*.02f,p.y*.02f,p.z*.03f,3));float m=ortho>0?mist*.10f:mist*(1-expf(-t/260))*.85f;col=mixv(col,mul(v(.55f,.70f,.80f),.35f+.75f*ao),cl(m,0,1));if(ortho<=0)col=mixv(col,v(.50f,.63f,.75f),(1-expf(-t/2600))*.75f);}
   dep+=t;}else dep+=1e6;
  sum=add(sum,col);}
  float*w=O+((size_t)j*W+i)*4;float m=1.f/(aa*aa);w[0]=sum.x*m;w[1]=sum.y*m;w[2]=sum.z*m;w[3]=dep*m;}
 FILE*f2=fopen(a[1],"wb");fwrite(O,16,(size_t)W*H,f2);fclose(f2);printf("%f %f %f  %f %f %f  %f %f %f\n",r.x,r.y,r.z,u.x,u.y,u.z,f.x,f.y,f.z);return 0;}
