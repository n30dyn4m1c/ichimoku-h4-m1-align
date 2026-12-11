// Do PO3 grids (multiples of 27/81/243/729 dollars) turn gold more often than shifted grids of the same spacing? Notes §93.
// gcc -O2 -o po3 po3_levels_test.c -lm; reads gold_M5.csv ("YYYY.MM.DD HH:MM,open,high,low,close", no header) from the working folder.
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#define M 300000
static double h[M],l[M],c[M],atr[M];static int ym[M];int n;
// events for grid S,offset o: touch of a level from >=R away; win= reverses R first, loss = goes R through
static void run(double S,double o,double rf,int from,int*w,int*t){
  int lo=(int)floor((1500-o)/S),hi=(int)ceil((6000-o)/S);*w=*t=0;
  for(int k=lo;k<=hi;k++){double L=k*S+o;int side=0; // side: armed from above(+1)/below(-1)
    int st=0;double R=0;int dir=0; // st1 = in event
    for(int i=0;i<n;i++){ if(ym[i]<from) continue; 
      if(st){ int back=dir>0?(h[i]>=L+R):(l[i]<=L-R), thr=dir>0?(l[i]<=L-R):(h[i]>=L+R);
        if(back||thr){ (*t)++; if(back&&!thr)(*w)++; st=0; side=0; if(back&&thr){(*t)--;} }
        else continue; }
      double A=atr[i]*rf;
      if(side==1&&l[i]<=L){st=1;dir=1;R=A;continue;}
      if(side==-1&&h[i]>=L){st=1;dir=-1;R=A;continue;}
      if(c[i]>=L+A)side=1; else if(c[i]<=L-A)side=-1;
    }}}
int main(){FILE*f=fopen("gold_M5.csv","r");char b[200];double day=0;int pd=0;double dh=0,dl=1e9,a=0;
 while(fgets(b,200,f)){int Y,Mo,D,H,Mi;double o,x,y,z;sscanf(b,"%d.%d.%d %d:%d,%lf,%lf,%lf,%lf",&Y,&Mo,&D,&H,&Mi,&o,&x,&y,&z);
  int d=Y*10000+Mo*100+D; if(d!=pd){ if(pd){double r=dh-dl;a=a?a*13/14+r/14:r;} pd=d;dh=0;dl=1e9;} if(x>dh)dh=x;if(y<dl)dl=y;
  h[n]=x;l[n]=y;c[n]=z;atr[n]=a?a:20;ym[n]=Y*100+Mo;n++;}
 int fr[2]={202301,202510};double Ss[4]={27,81,243,729},rf[3]={.25,.5,1};
 for(int p=0;p<2;p++)for(int s=0;s<4;s++)for(int r=0;r<3;r++){double S=Ss[s];int N=0,ge=0;double sum=0,sq=0,p0=0;int w0=0,t0=0;int K=S<100?(int)S:243;
   for(int q=0;q<K;q++){int w,t;run(S,q*S/K,rf[r],fr[p],&w,&t);double x=t?(double)w/t:.5;if(q==0){p0=x;w0=w;t0=t;}else{N++;sum+=x;sq+=x*x;if(x>=p0)ge++;}}
   double m=sum/N;printf("%s  grid %3.0f  target %.2f day-range: PO3 reversed %3d of %3d = %4.1f%% | other grids avg %4.1f%% (sd %.1f) | share of other grids as good or better %3.0f%%\n",p?"Oct25+":"2023+ ",S,rf[r],w0,t0,100*p0,100*m,100*sqrt(sq/N-m*m),100.*ge/N);}
 // swings: zigzag with threshold f*ATR
 for(int p=0;p<2;p++)for(int z=0;z<2;z++){double th=z?2.0:1.0;static double sw[20000];int m=0;int d=1;double e=0;int st=0;
  for(int i=0;i<n;i++){if(ym[i]<fr[p])continue;if(!st){e=h[i];st=1;continue;}double A=atr[i]*th;
   if(d==1){if(h[i]>e)e=h[i];else if(l[i]<=e-A){sw[m++]=e;d=-1;e=l[i];}}else{if(l[i]<e)e=l[i];else if(h[i]>=e+A){sw[m++]=e;d=1;e=h[i];}}}
  for(int s=0;s<4;s++){double S=Ss[s];int K=S<100?(int)S:243;double p0=0,sum=0;int ge=0;for(int q=0;q<K;q++){double o=q*S/K;double a2=0;for(int i=0;i<m;i++){double r=fmod(sw[i]-o+10*S,S);if(r>S/2)r=S-r;a2+=r/S;}a2/=m;if(!q)p0=a2;else{sum+=a2;if(a2<=p0)ge++;}}
   printf("%s swings>=%.0f day-range n=%d grid %3.0f: avg distance to PO3 %.3f of spacing, other grids %.3f, share as close or closer %3.0f%%\n",p?"Oct25+":"2023+ ",th,m,S,p0,sum/(K-1),100.*ge/(K-1));}}
}
