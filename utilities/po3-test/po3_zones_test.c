// PO3 dealing ranges: do discount / equilibrium / premium mean anything on gold? Notes section 95.
// A range of S dollars (27/81/243/729) runs from one multiple of S to the next. Equilibrium = its middle ninth
// (for 729: 324-405, the two inner 81 multiples around the midpoint); below is discount, above is premium.
// Each claim is a race between two prices the same distance away, so a random walk gives 50% (RETEST: 66.7%).
// Control: the same grid shifted by q/81 of its spacing.
// gcc -O2 -o po3z po3_zones_test.c -lm; ./po3z m1.txt   ("YYYYMMDD open high low close" per M1 bar, oldest first)
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#define K 81
#define NT 13
#define NP 3
static float *P; static int *D; static signed char *T; static long n; // price path points, date, D1 trend (+1/-1/0)
static int *C,*CD; static signed char *CT; static long m,cap;         // lattice walk: unit = S/36
static const char*NM[NT]={
 "DISC/PREM FADE   quarter reached from mid: back to mid before the boundary",
 "  same, with the D1 trend (buy discount in uptrend, sell premium in downtrend)",
 "  same, against the D1 trend",
 "  same, discount buys only",
 "  same, premium sells only",
 "BOUNDARY TO EQ   quarter reached from boundary: on to mid before the boundary",
 "EQ: CROSS        mid reached from a boundary: far boundary before the same one",
 "EQ: RETEST       mid reached from a boundary: back to that quarter before far boundary",
 "EQ EDGE REJECTS  near edge reached from boundary: 2/9 back before 2/9 through",
 "EQ EXIT RUNS     far edge reached from boundary: 2/9 on before 2/9 back",
 "THIRD REJECTS    1/3 line reached from boundary: 2/9 back before 2/9 through",
 "BOUNDARY TURNS   boundary reached from mid: that mid before the next range's mid",
 "TIME IN EQ       share of time in the middle ninth (no-effect: 11.1%)"};
static long W[NT][NP][K],N[NT][NP][K];
static int per(int d){return d<20230101?1:2;}
static void add(int t,int q,int d,int win){int p=per(d);W[t][0][q]+=win;N[t][0][q]++;W[t][p][q]+=win;N[t][p][q]++;}
static void rec(int c,long i){if(m==cap){cap=cap?cap*2:1<<20;C=realloc(C,cap*4);CD=realloc(CD,cap*4);CT=realloc(CT,cap);}C[m]=c;CD[m]=D[i];CT[m]=T[i];m++;}
// first of a,b reached after i: 1 = a, 0 = b, -1 = open at the end
static int race(long i,int a,int b){for(long j=i+1;j<m;j++){if(C[j]==a)return 1;if(C[j]==b)return 0;}return -1;}
static int fl(int a){return a>=0?a/36:-((35-a)/36);}
static void grid(double S,int q){double o=q*S/K,u=S/36;m=0;int c=(int)floor((P[0]-o)/u);
 long eq=0,e1=0,tt1=0;
 for(long i=0;i<n;i++){double y=(P[i]-o)/u;while(y>=c+1){c++;rec(c,i);}while(y<=c-1){c--;rec(c,i);}
  if(i%4==3){int f=(int)floor(y);int r=f-36*fl(f);int in=r>=16&&r<20;int b=D[i]<20230101;if(b){e1+=in;tt1++;}eq+=in;}}
 long tot=n/4;W[12][0][q]=eq;N[12][0][q]=tot;W[12][1][q]=e1;N[12][1][q]=tt1;W[12][2][q]=eq-e1;N[12][2][q]=tot-tt1;
 int lastB=-9999999,lastBM=-9999999; // last boundary; last boundary-or-mid
 int aq=0,am=0,an=0,af=0,at=0;       // armed flags since that boundary visit
 for(long i=0;i<m;i++){int x=C[i],r=x-36*fl(x),d=CD[i];
  if(r==0){ if(lastBM!=-9999999&&lastBM!=x&&abs(lastBM-x)==18){int w=race(i,lastBM,2*x-lastBM);if(w>=0)add(11,q,d,w);}
   lastB=lastBM=x;am=an=af=at=1;aq=1;continue;}
  if(r==18){ if(am&&abs(x-lastB)==18){int far=2*x-lastB;int w=race(i,far,lastB);if(w>=0)add(6,q,d,w);
    w=race(i,(x+lastB)/2,far);if(w>=0)add(7,q,d,w);am=0;}
   lastBM=x;aq=1;continue;}
  if((r==9||r==27)&&aq&&lastBM!=-9999999&&abs(x-lastBM)==9){aq=0;int other=2*x-lastBM;
   if((lastBM-36*fl(lastBM))==18){int w=race(i,lastBM,other);if(w>=0){add(0,q,d,w);int dir=r==9?1:-1;if(CT[i])add(CT[i]==dir?1:2,q,d,w);add(r==9?3:4,q,d,w);}}
   else{int w=race(i,other,lastBM);if(w>=0)add(5,q,d,w);}
  }
  if(lastB!=-9999999){int g=x-lastB,s=g>0?1:-1;g=abs(g);
   if(g==16&&an){an=0;int w=race(i,x-8*s,x+8*s);if(w>=0)add(8,q,d,w);}
   if(g==20&&af){af=0;int w=race(i,x+8*s,x-8*s);if(w>=0)add(9,q,d,w);}
   if(g==12&&at){at=0;int w=race(i,x-8*s,x+8*s);if(w>=0)add(10,q,d,w);}}
 }}
int main(int c,char**v){FILE*f=fopen(v[1],"r");long cp=1<<24;P=malloc(cp*4);D=malloc(cp*4);T=malloc(cp);char b[200];
 static double dc[9000];int nd=0,pd=0,tr=0;double last=0;
 while(fgets(b,200,f)){int d;double o,h,l,cl;if(sscanf(b,"%d %lf %lf %lf %lf",&d,&o,&h,&l,&cl)!=5)continue;
  if(d!=pd){if(pd){dc[nd++]=last;if(nd>=50){double s=0;for(int i=nd-50;i<nd;i++)s+=dc[i];tr=last>s/50?1:-1;}}pd=d;}
  last=cl;if(n+4>cp){cp+=1<<22;P=realloc(P,cp*4);D=realloc(D,cp*4);T=realloc(T,cp);}
  double x[4]={o,cl>=o?l:h,cl>=o?h:l,cl};for(int k=0;k<4;k++){P[n]=x[k];D[n]=d;T[n]=tr;n++;}}
 double Ss[4]={27,81,243,729};const char*pn[NP]={"2010-26","2010-22","2023-26"};
 for(int s=0;s<4;s++){memset(W,0,sizeof W);memset(N,0,sizeof N);for(int q=0;q<K;q++)grid(Ss[s],q);
  printf("\n=== range %.0f ===\n",Ss[s]);
  for(int t=0;t<NT;t++){printf("%s\n",NM[t]);for(int p=0;p<NP;p++){if(!N[t][p][0])continue;double a=100.*W[t][p][0]/N[t][p][0],sm=0,sq=0;int g=0,k=0;
    for(int q=4;q<=K-4;q++){if(!N[t][p][q])continue;double z=100.*W[t][p][q]/N[t][p][q];sm+=z;sq+=z*z;k++;if(z>=a)g++;}
    sm/=k;printf("    %s  PO3 %5.1f%% of %-8ld shifted %5.1f%% (sd %.1f)  as high or higher: %3.0f%%\n",pn[p],a,N[t][p][0],sm,sqrt(fmax(0,sq/k-sm*sm)),100.*g/k);}}}
}
