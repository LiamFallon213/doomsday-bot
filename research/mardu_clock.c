/* How fast does Mardu Energy kill a Doomsday player? Plays the real list (metagame.py) against someone who
 * doesn't interact, and saves the full spread of damage, so any life total can be read off later.
 *
 *   gcc -O3 -march=native -o mardu_clock mardu_clock.c -lm
 *   ./mardu_clock 500000 20261225 > games.csv             whole games
 *   ./mardu_clock 100000 20261226 boards > boards.csv     set boards
 *   ./mardu_clock 100000 20261228 boards variants > variants.csv
 *   ./mardu_clock 500000 20261230 cards > mardu_cards.csv    which cards they have for you
 *   ./mardu_clock 1 7 5                                   print 5 games turn by turn
 *
 * What is played: lands with their colors, fetches, energy, Guide of Souls' pump, Ocelot Pride's cats, Amped Raptor's
 * free spell, Ragavan (cast or dashed, with Treasure), Bowmasters' ping and Army, Goblin Bombardment and Ajani flipping.
 * Each turn it also works out the most damage they could do by going all in, and they do that only when it kills. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

enum { AJANI, RAPTOR, GUIDE, PEDDLER, OCELOT, BOW, RAG, DISCHARGE, SWORDS, BOMB, PRISON, SEIZE, FETCH, CRYPT, PARLOR, SHRINE,
       PLAINS, FOUNDRY, STRIP, SWAMP, NCARDS };
enum { W = 1, R = 2, B = 4, ANY = 7 };
static const int COPIES[NCARDS] = {4,4,4,4,4,4,2,2,4,3,2,0, 11,1,1,2,1,2,4,1};       /* the main deck: 60 */
static const int MV[NCARDS] = {2,2,1,2,1,2,1,1,1,2,1,1};
#define MAXT 6
#define MAXD 25
#define MAXC 40

typedef struct { int8_t kind, pow, sick, fly; } Cr;   /* kind: a card, or 100 cat warrior, 101 cat, 102 army */
typedef struct {
  int8_t deck[60]; int top, n;                 /* the library */
  int8_t hand[24]; int nh;
  int8_t land[16]; int nl; int parlor;         /* color masks; 0 = Strip Mine. parlor: one land is tapped this turn */
  Cr cr[MAXC]; int nc;
  int energy, treasure, bomb, walker, cum, gained;
  int discards, raghits, strips_seen;
  int sw_ready, dis_ready, bow_ready;          /* could cast these on your turn, after what they did on theirs */
} S;

static uint64_t rs[2];
static inline uint64_t rnd64(void){ uint64_t a=rs[0],b=rs[1]; rs[0]=b; a^=a<<23; rs[1]=a^b^(a>>17)^(b>>26); return rs[1]+b; }
static inline int rnd(int n){ return (int)(((rnd64()>>32)*(uint64_t)n)>>32); }

static int blockers = 0, hold = 0, post = 0, answered = 0, trace = 0, early = 0;
static const char*NAME[]={"Ajani","Raptor","Guide","Peddler","Ocelot","Bowmasters","Ragavan","Discharge","Swords","Bombardment","Prison","Thoughtseize","fetch","BloodCrypt","Parlor","Shrine","Plains","Foundry","StripMine","Swamp"};

static void add(S*s,int kind,int pow,int sick){
  if(s->nc>=MAXC) return;
  s->cr[s->nc++]=(Cr){(int8_t)kind,(int8_t)pow,(int8_t)sick,0};
  for(int i=0;i<s->nc-1;i++) if(s->cr[i].kind==GUIDE){ s->energy++; s->gained=1; }
}
static int has(S*s,int kind){ for(int i=0;i<s->nc;i++) if(s->cr[i].kind==kind) return i; return -1; }
static int guides(S*s){ int g=0; for(int i=0;i<s->nc;i++) g+=s->cr[i].kind==GUIDE; return g; }
static int is_cat(int k){ return k==OCELOT||k==100||k==101; }
static int red(S*s){ return s->bomb||has(s,RAPTOR)>=0||has(s,RAG)>=0; }
static int draw(S*s){ if(s->top>=s->n) return -1; int c=s->deck[s->top++]; if(s->nh<24) s->hand[s->nh++]=c; return c; }
static void drop(S*s,int i){ s->hand[i]=s->hand[--s->nh]; }

/* colored pips and generic for each way to use a card. DASH is Ragavan for {1}{R}. */
#define DASH 30
static int pips(int c,int*p){
  switch(c){ case GUIDE: case OCELOT: case SWORDS: case PRISON: p[0]=W; return 1;
    case RAG: case DISCHARGE: p[0]=R; return 1; case SEIZE: p[0]=B; return 1;
    case AJANI: p[0]=W; p[1]=0; return 2; case RAPTOR: case BOMB: case DASH: p[0]=R; p[1]=0; return 2;
    case PEDDLER: p[0]=W; p[1]=B; return 2; case BOW: p[0]=B; p[1]=0; return 2; }
  return 99;
}
static int assign(const int*p,int np,int i,const int8_t*src,int ns,unsigned used){
  if(i==np) return 1;
  for(int k=0;k<ns;k++) if(!(used>>k&1) && (p[i]==0 || (src[k]&p[i]))) if(assign(p,np,i+1,src,ns,used|1u<<k)) return 1;
  return 0;
}
static int can_pay(const int*cards,int n,const int8_t*src,int ns,int reserve){
  int p[16],np=0;
  for(int pass=0;pass<2;pass++) for(int i=0;i<n;i++){ int q[2],m=pips(cards[i],q); for(int j=0;j<m;j++) if((q[j]!=0)==(pass==0)) { if(np>=16) return 0; p[np++]=q[j]; } }
  if(reserve){ memmove(p+1,p,sizeof(int)*np); p[0]=W; np++; }
  return np<=ns && assign(p,np,0,src,ns,0);
}
static int sources(S*s,int8_t*src){ int n=0; for(int i=0;i<s->nl;i++){ if(i==s->nl-1&&s->parlor) continue; src[n++]=s->land[i]; }
  for(int i=0;i<s->treasure&&n<14;i++) src[n++]=ANY; return n; }

/* --- the most damage possible this turn, given what's cast --------------------------------------- */
static int attack_now(S*s,int dash,int pump_energy){
  int dmg=0,top=0,g=guides(s),any=dash;
  for(int i=0;i<s->nc;i++) if(!s->cr[i].sick){ any=1; dmg+=s->cr[i].pow; if(!s->cr[i].fly&&s->cr[i].pow>top) top=s->cr[i].pow; }
  if(dash){ dmg+=2; if(2>top) top=2; }
  int p=pump_energy/3; if(p>g) p=g;
  if(any) dmg+=2*p;
  if(blockers) dmg-=top;                       /* one blocker stops the biggest attacker on the ground */
  return dmg<0?0:dmg;
}
static int allin(S*s,const int*cards,int n){
  S t; memcpy(&t,s,sizeof(S)); int ping=0,dash=0;
  for(int i=0;i<n;i++) if(cards[i]==GUIDE) add(&t,GUIDE,1,1);
  for(int i=0;i<n;i++) switch(cards[i]){
    case DASH: dash=1; break;
    case BOW: ping++; add(&t,BOW,1,1); if(has(&t,102)<0) add(&t,102,1,1); break;
    case BOMB: t.bomb=1; break;
    case AJANI: if(has(&t,AJANI)<0) add(&t,AJANI,1,1); add(&t,100,2,1); break;
    case RAPTOR: add(&t,RAPTOR,2,1); t.energy+=2; break;
    case PEDDLER: add(&t,PEDDLER,2,1); break; case OCELOT: add(&t,OCELOT,1,1); break; case RAG: add(&t,RAG,2,1); break; }
  int d=attack_now(&t,dash,t.energy)+ping, body=t.nc+dash;
  if(t.walker&&red(&t)){ body++; d+=body; }
  if(t.bomb){
    int cat=0; for(int i=0;i<t.nc;i++) cat|=is_cat(t.cr[i].kind);
    int flat=body, flip=0;
    if(has(&t,AJANI)>=0&&cat) flip=1+2*(body-1);       /* sacrifice a Cat, flip, make one and deal damage, sacrifice the rest */
    d+=flip>flat?flip:flat;
  }
  return d;
}

/* --- choosing what to cast -------------------------------------------------------------------- */
typedef struct { int best[10],nb; double val; int bestd[10],nd,dmg; } Pick;
static double value(S*s,int c){
  switch(c){ case AJANI: return has(s,AJANI)>=0||s->walker?2.4:4.2; case RAPTOR: return 3.8; case PEDDLER: return s->discards?2.6:3.5; case BOW: return 3.2;
    case SEIZE: return s->discards?1.6:2.6; case BOMB: return s->bomb?0.1:(s->nc>=2?3.3:1.2); case RAG: return has(s,RAG)>=0?0:2.6; case DASH: return has(s,RAG)>=0?0:2.0;
    case GUIDE: return 2.3; case OCELOT: return 2.3; }
  return 0;
}
static void search(S*s,const int*opt,int no,int i,int*cur,int n,double v,const int8_t*src,int ns,int reserve,int dashed,Pick*P,int want_dmg){
  if(want_dmg){ int d=allin(s,cur,n); if(d>P->dmg){ P->dmg=d; P->nd=n; memcpy(P->bestd,cur,sizeof(int)*n);} }
  else if(v>P->val){ P->val=v; P->nb=n; memcpy(P->best,cur,sizeof(int)*n); }
  for(int k=i;k<no&&n<8;k++){
    int c=opt[k]; if(c==DASH&&dashed) continue;
    cur[n]=c;
    if(!can_pay(cur,n+1,src,ns,reserve)) continue;
    search(s,opt,no,k+1,cur,n+1,v+value(s,c)-(c==PEDDLER||c==AJANI||c==BOW||c==RAPTOR?0:0.02),src,ns,reserve,dashed||c==DASH||c==RAG,P,want_dmg);
  }
}
static void take(S*s,int c){ if(c==DASH) c=RAG; for(int i=0;i<s->nh;i++) if(s->hand[i]==c){ drop(s,i); return; } }

static void enter(S*s,int c){
  switch(c){
    case AJANI: if(has(s,AJANI)<0&&!s->walker) add(s,AJANI,1,1); add(s,100,2,1); break;
    case RAPTOR: { add(s,RAPTOR,2,1); s->energy+=2; break; }
    case BOW: { s->cum+=1; add(s,BOW,1,1); int a=has(s,102); if(a>=0) s->cr[a].pow++; else add(s,102,1,1); break; }
    case PEDDLER: add(s,PEDDLER,2,1); s->discards++; break;
    case SEIZE: s->discards++; break;
    case OCELOT: add(s,OCELOT,1,1); break; case GUIDE: add(s,GUIDE,1,1); break; case RAG: add(s,RAG,2,1); break;
    case BOMB: s->bomb=1; break; }
}
static void play_land(S*s){
  if(early&&s->nl>=1) for(int i=0;i<s->nh;i++) if(s->hand[i]==STRIP){ drop(s,i); s->parlor=0; return; }  /* used on you, not kept as a land */
  int have=0; for(int i=0;i<s->nl;i++) have|=s->land[i];
  int bi=-1; double bv=-1;
  for(int i=0;i<s->nh;i++){ int c=s->hand[i]; if(c<FETCH) continue; double v=0;
    int m = c==CRYPT?R|B : c==PARLOR?R|W : c==SHRINE?W|B : c==FOUNDRY?R|W : c==PLAINS?W : c==SWAMP?B : 0;
    if(c==FETCH) v=3.0; else if(c==STRIP) v=0.2; else { v=1.0; for(int b=1;b<8;b<<=1) if((m&b)&&!(have&b)) v+=1; if(!(have&W)&&!(m&W)) v-=0.9; if(c==PARLOR) v-=s->nl<3?0.8:0; }
    if(have==ANY&&c==FETCH) v=2.0;
    if(v>bv){ bv=v; bi=i; } }
  s->parlor=0;
  if(bi<0) return;
  int c=s->hand[bi]; drop(s,bi); int m=0;
  if(c==FETCH){                                   /* every fetch here can find any of the dual lands */
    int need[3]={0,0,0}; for(int i=0;i<s->nh;i++){ int q[2],k=pips(s->hand[i],q); if(k>2) continue; for(int j=0;j<k;j++){ need[0]+=q[j]==W; need[1]+=q[j]==R; need[2]+=q[j]==B; } }
    static const int duals[3][2]={{FOUNDRY,W|R},{SHRINE,W|B},{CRYPT,R|B}}; double best=-1; int bk=-1,bat=-1;
    for(int d=0;d<3;d++){ int at=-1; for(int i=s->top;i<s->n;i++) if(s->deck[i]==duals[d][0]){ at=i; break; } if(at<0) continue;
      double v=0; for(int b=0;b<3;b++) if(duals[d][1]>>b&1) v+=(have>>b&1?0.2:1.0)*(need[b]+0.5)+(b==0&&!(have&W)?1.5:0);
      if(v>best){ best=v; bk=d; bat=at; } }
    if(bk>=0){ m=duals[bk][1]; s->deck[bat]=s->deck[--s->n]; }
    else { for(int i=s->top;i<s->n;i++) if(s->deck[i]==PLAINS||s->deck[i]==SWAMP){ m=s->deck[i]==PLAINS?W:B; s->deck[i]=s->deck[--s->n]; break; } }
    for(int i=s->n-1;i>s->top;i--){ int j=s->top+rnd(i-s->top+1); int8_t x=s->deck[i]; s->deck[i]=s->deck[j]; s->deck[j]=x; }
    if(!m) return;
  } else m = c==CRYPT?R|B : c==PARLOR?R|W : c==SHRINE?W|B : c==FOUNDRY?R|W : c==PLAINS?W : c==SWAMP?B : 0;
  if(c==STRIP) s->strips_seen++;
  s->land[s->nl++]=m; s->parlor=c==PARLOR;
}

/* One turn. Returns the most damage they could have dealt in total by the end of it, going all in. */
static int turn(S*s,int drawit){
  for(int i=0;i<s->nc;i++) s->cr[i].sick=0;
  s->gained=0;
  if(drawit) draw(s);
  play_land(s);
  int8_t src[16]; int ns=sources(s,src);
  int opt[26],no=0,sw=0; for(int i=0;i<s->nh;i++){ int c=s->hand[i]; if(c==SWORDS) sw=1; if(c<FETCH&&c!=SWORDS&&c!=DISCHARGE&&c!=PRISON) opt[no++]=c; if(c==RAG) opt[no++]=DASH; }
  int cur[10]; Pick P={.val=-1,.dmg=-1};
  search(s,opt,no,0,cur,0,0,src,ns,0,0,&P,1);
  int best=s->cum+P.dmg;
  P.val=-1; search(s,opt,no,0,cur,0,0,src,ns,hold&&sw,0,&P,0);
  if(P.val<0) search(s,opt,no,0,cur,0,0,src,ns,0,0,&P,0);
  { int x[10],keep=0; memcpy(x,P.best,sizeof(int)*P.nb); for(int i=0;i<s->nh;i++) keep|=1<<s->hand[i];
    x[P.nb]=SWORDS; s->sw_ready=(keep>>SWORDS&1)&&can_pay(x,P.nb+1,src,ns,0);
    x[P.nb]=DISCHARGE; s->dis_ready=(keep>>DISCHARGE&1)&&can_pay(x,P.nb+1,src,ns,0);
    int nb=0,cast=0; for(int i=0;i<s->nh;i++) nb+=s->hand[i]==BOW; for(int i=0;i<P.nb;i++) cast+=P.best[i]==BOW;
    x[P.nb]=BOW; s->bow_ready=nb>cast&&can_pay(x,P.nb+1,src,ns,0); }
  if(trace){ printf("   hand:"); for(int i=0;i<s->nh;i++) printf(" %s",NAME[s->hand[i]]); printf(" | lands"); for(int i=0;i<s->nl;i++) printf(" %d%s",s->land[i],i==s->nl-1&&s->parlor?"(tapped)":""); printf(" | all in: %d (total %d) with",P.dmg,best); for(int i=0;i<P.nd;i++) printf(" %s",P.bestd[i]==DASH?"dash":NAME[P.bestd[i]]); printf(" | casts"); for(int i=0;i<P.nb;i++) printf(" %s",P.best[i]==DASH?"dash":NAME[P.best[i]]); printf("\n"); }
  int used=0,dash=0; static const int order[]={GUIDE,OCELOT,RAG,DASH,BOMB,AJANI,PEDDLER,SEIZE,BOW,RAPTOR};
  for(unsigned o=0;o<sizeof order/sizeof*order;o++) for(int i=0;i<P.nb;i++) if(P.best[i]==order[o]){
    int q[2],c=order[o]; used+=pips(c,q); take(s,c);
    if(c==DASH){ dash=1; for(int j=0;j<s->nc;j++) if(s->cr[j].kind==GUIDE){ s->energy++; s->gained=1; } } else enter(s,c);
    if(c==RAPTOR){ int f=-1; while(s->top<s->n){ f=s->deck[s->top++]; if(f<FETCH) break; f=-1; }
      if(f>=0&&f!=SWORDS&&f!=DISCHARGE&&f!=PRISON&&MV[f]<=s->energy&&!(f==BOMB&&s->bomb)){ s->energy-=MV[f]; enter(s,f); if(f==RAPTOR){} } } }
  int lands=s->nl-(s->parlor?1:0); if(used>lands){ s->treasure-=used-lands; if(s->treasure<0) s->treasure=0; }
  /* combat */
  int g=guides(s),any=dash; for(int i=0;i<s->nc;i++) any|=!s->cr[i].sick;
  while(any&&g-->0&&s->energy>=3){ int bi=-1; for(int i=0;i<s->nc;i++) if(!s->cr[i].sick&&(bi<0||s->cr[i].pow>s->cr[bi].pow)) bi=i; if(bi<0) break; s->energy-=3; s->cr[bi].pow+=2; s->cr[bi].fly=1; }
  int d=attack_now(s,dash,0); s->cum+=d;
  int rag=dash; { int i=has(s,RAG); if(i>=0&&!s->cr[i].sick) rag=1; } if(blockers) rag=0;
  if(rag){ s->treasure++; s->raghits++; }
  { int i=has(s,OCELOT); if(i>=0&&!s->cr[i].sick&&(!blockers||s->nc>1)) s->gained=1; }
  if(dash&&s->nh<24) s->hand[s->nh++]=RAG;
  /* Ajani */
  if(s->walker){ add(s,100,2,1); if(red(s)) s->cum+=s->nc; else for(int i=0;i<s->nc;i++) if(is_cat(s->cr[i].kind)) s->cr[i].pow+=0; }
  else if(s->bomb&&has(s,AJANI)>=0){ int c=-1; for(int i=0;i<s->nc;i++) if(is_cat(s->cr[i].kind)&&(c<0||s->cr[i].pow<s->cr[c].pow)) c=i;
    if(c>=0){ s->cr[c]=s->cr[--s->nc]; int a=has(s,AJANI); s->cr[a]=s->cr[--s->nc]; s->walker=1; s->cum+=1; add(s,100,2,1); s->cum+=s->nc; } }
  /* end step: Ocelot Pride */
  if(s->gained){ int oc=0; for(int i=0;i<s->nc;i++) oc+=s->cr[i].kind==OCELOT; while(oc--) add(s,101,1,1); }
  if(s->cum>best) best=s->cum;
  if(trace){ printf("   dealt %d this turn, %d in total. energy %d, treasure %d%s%s. board:",d,s->cum,s->energy,s->treasure,s->bomb?", Bombardment":"",s->walker?", Ajani flipped":""); for(int i=0;i<s->nc;i++) printf(" %s(%d)%s",s->cr[i].kind<20?NAME[s->cr[i].kind]:s->cr[i].kind==100?"CatWarrior":s->cr[i].kind==101?"Cat":"Army",s->cr[i].pow,s->cr[i].sick?"*":""); printf("\n"); }
  while(s->nh>7){ int w=0; for(int i=0;i<s->nh;i++) if(s->hand[i]>=FETCH) w=i; drop(s,w); }
  return best;
}
static int power(S*s){ int p=0; for(int i=0;i<s->nc;i++) p+=s->cr[i].pow; return p; }

static void shuffle_new(S*s){
  memset(s,0,sizeof*s); int c[NCARDS]; memcpy(c,COPIES,sizeof c);
  if(post){ c[SEIZE]=4; c[DISCHARGE]=0; c[PRISON]=0; }        /* post-board: 4 Thoughtseize for the dead removal */
  for(int k=0;k<NCARDS;k++) for(int i=0;i<c[k];i++) s->deck[s->n++]=k;
  for(int i=s->n-1;i>0;i--){ int j=rnd(i+1); int8_t t=s->deck[i]; s->deck[i]=s->deck[j]; s->deck[j]=t; }
}
static int keepable(S*s,int size){
  int l=0,col=0,one=0,play=0; for(int i=0;i<s->nh;i++){ int c=s->hand[i]; if(c>=FETCH){ l++; col+=c!=STRIP; } else { if(c==GUIDE||c==OCELOT||c==RAG) one++; if(c!=SWORDS&&c!=DISCHARGE&&c!=PRISON&&c!=BOMB) play++; } }
  if(size<=5) return 1;
  return col>=1&&l<=5-(size<7)&&play>=1&&(l>=2||one>=2);
}
static void open_hand(S*s){
  for(int size=7;;size--){ shuffle_new(s); for(int i=0;i<7;i++) draw(s);
    if(keepable(s,size)){ while(s->nh>size){ int l=0; for(int i=0;i<s->nh;i++) l+=s->hand[i]>=FETCH; int w=-1; for(int i=0;i<s->nh;i++){ int c=s->hand[i]; if(l>3?c>=FETCH:(c==PRISON||c==DISCHARGE||c==SWORDS||c==BOMB)) w=i; } if(w<0) w=0; drop(s,w); } return; } }
}

/* --- what gets counted ------------------------------------------------------------------------- */
typedef struct { long n; long hist[MAXT][MAXD]; double lands,hand,pow; long disc[MAXT],rag[MAXT],strip[MAXT],swords[MAXT],swr[MAXT],burn[MAXT],bow[MAXT],bowplay[MAXT]; } Cell;
static void untapped_ready(S*s,Cell*c,int k,int spentAll){ (void)spentAll;
  int sw=0; for(int i=0;i<s->nh;i++) sw|=s->hand[i]==SWORDS; c->swords[k]+=sw; c->swr[k]+=s->sw_ready; c->burn[k]+=s->dis_ready; c->bow[k]+=s->bow_ready; }
static void follow(S*s,Cell**cells,int nc,int K){
  for(int a=0;a<answered&&s->nc;a++){ int bi=0; for(int i=0;i<s->nc;i++) if(s->cr[i].pow>s->cr[bi].pow) bi=i; s->cr[bi]=s->cr[--s->nc]; }
  int best=0,d0=s->discards,r0=s->raghits; s->cum=0;
  int bowp=has(s,BOW)>=0;
  for(int i=0;i<nc;i++){ cells[i]->n++; cells[i]->lands+=s->nl; cells[i]->hand+=s->nh; cells[i]->pow+=power(s); }
  int strip=0; for(int i=0;i<s->nh;i++) strip|=s->hand[i]==STRIP;
  for(int k=0;k<K;k++){
    int before=s->strips_seen,b=turn(s,1); if(b>best) best=b; if(s->strips_seen>before) strip=1;
    for(int i=0;i<s->nh;i++) strip|=s->hand[i]==STRIP;
    int h=best>=MAXD?MAXD-1:best; bowp|=has(s,BOW)>=0;
    for(int i=0;i<nc;i++){ Cell*c=cells[i]; c->hist[k][h]++; c->disc[k]+=s->discards>d0; c->rag[k]+=s->raghits>r0; c->strip[k]+=strip; c->bowplay[k]+=bowp; untapped_ready(s,c,k,0); }
  }
}
static void out(const char*fam,const char*key,Cell*c,int K){
  if(c->n<400) return;
  for(int k=0;k<K;k++){ printf("%s,%s,%ld,%d,%.2f,%.2f,%.2f",fam,key,c->n,k+1,c->lands/c->n,c->hand/c->n,c->pow/c->n);
    long cum=0; for(int d=MAXD-1;d>0;d--){ cum+=c->hist[k][d]; c->hist[k][d]=cum; } for(int d=1;d<=20;d++) printf(",%.4f",(double)c->hist[k][d]/c->n);
    printf(",%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f\n",(double)c->disc[k]/c->n,(double)c->rag[k]/c->n,(double)c->strip[k]/c->n,(double)c->swords[k]/c->n,(double)c->swr[k]/c->n,(double)c->burn[k]/c->n,(double)c->bow[k]/c->n,(double)c->bowplay[k]/c->n); }
}

/* A set board: these permanents, ready to attack, no energy saved up, and random cards in hand. */
static void set_board(const char*name,const int*cards,int l,int h,int bl,long M){
  static Cell c1; char key[160]; memset(&c1,0,sizeof c1); blockers=0;
  for(long g=0;g<M;g++){ S s; shuffle_new(&s);
    static const int8_t cols[4]={W|R,W|B,W|R,R|B}; static const int took[4]={FOUNDRY,SHRINE,FOUNDRY,CRYPT};
    for(int i=0;i<l;i++) s.land[s.nl++]=cols[i];
    for(int i=0;i<l;i++) for(int j=0;j<s.n;j++) if(s.deck[j]==took[i]){ s.deck[j]=s.deck[--s.n]; break; }
    for(int i=0;cards[i]>=0;i++){ for(int j=0;j<s.n;j++) if(s.deck[j]==cards[i]){ s.deck[j]=s.deck[--s.n]; break; } enter(&s,cards[i]); }
    for(int i=s.n-1;i>0;i--){ int j=rnd(i+1); int8_t x=s.deck[i]; s.deck[i]=s.deck[j]; s.deck[j]=x; }
    s.discards=0; s.energy=0;
    for(int i=0;i<h;i++) draw(&s);
    blockers=bl; Cell*c[1]={&c1}; follow(&s,c,1,4); blockers=0; }
  if(hold||post){ sprintf(key,"%s lands=%d hand=%d %s",name,l,h,hold?"holds_swords":"post"); out("board_variant",key,&c1,4); return; }
  if(bl&&cards[0]>=0&&cards[1]>=0){ sprintf(key,"%s lands=%d hand=%d blocker",name,l,h); out("board_variant",key,&c1,4); return; }
  sprintf(key,"%s lands=%d hand=%d blockers=%d",name,l,h,bl); out("board",key,&c1,4);
}

/* --- which cards they have for you ------------------------------------------------------------------
 * Normal games until Doomsday resolves. Then: what's in their hand (0 turns), and what they could do to you on
 * each turn you give them, if they wanted to do that and nothing else. Discard, Ragavan and Strip Mine count
 * once they've had one chance at it; the rest have to be in hand on the last of those turns.
 * Games where Ragavan is already in play are left out of the Ragavan column: you'd see it. */
enum { H_STRIP, H_RAG, H_DISC, H_SWORDS, H_BURN, H_BOW, H_N };
typedef struct { long n[H_N]; long yes[4][H_N]; } Have;
static int in_hand(S*s,int c){ for(int i=0;i<s->nh;i++) if(s->hand[i]==c) return 1; return 0; }
static int could(S*s,int c,int want,const int8_t*src,int ns){ return in_hand(s,want)&&can_pay(&c,1,src,ns,0); }
static void have_cards(long N){
  static const char*NM[H_N]={"strip_mine","ragavan","discard","swords","discharge","bowmasters"};
  printf("turns_had,post,strips_early,lands,games,turns_given"); for(int i=0;i<H_N;i++) printf(",%s",NM[i]); printf("\n");
  for(post=0;post<2;post++) for(early=0;early<2;early++) for(int t=1;t<=4;t++){
    static Have h[5]; memset(h,0,sizeof h); int was=early;
    for(long g=0;g<N;g++){ S s; early=was; open_hand(&s); int play=g&1; for(int j=0;j<t;j++) turn(&s,!(j==0&&play));
      Have*x=&h[s.nl>4?4:s.nl]; int seen_rag=has(&s,RAG)>=0; early=0;
      for(int i=0;i<H_N;i++) x->n[i]+=!(i==H_RAG&&seen_rag);
      x->yes[0][H_STRIP]+=0; x->yes[0][H_SWORDS]+=in_hand(&s,SWORDS); x->yes[0][H_BURN]+=in_hand(&s,DISCHARGE); x->yes[0][H_BOW]+=in_hand(&s,BOW);
      int strip=0,rag=0,disc=0;
      for(int k=1;k<4;k++){
        /* look at the turn after its draw and land drop, then let them play it out as usual */
        S u; memcpy(&u,&s,sizeof(S)); draw(&u); strip|=in_hand(&u,STRIP); play_land(&u);
        int8_t src[16]; int ns=sources(&u,src);
        rag|=could(&u,DASH,RAG,src,ns)||(k>1&&has(&u,RAG)>=0); disc|=could(&u,PEDDLER,PEDDLER,src,ns)||could(&u,SEIZE,SEIZE,src,ns);
        x->yes[k][H_STRIP]+=strip; x->yes[k][H_RAG]+=rag&&!seen_rag; x->yes[k][H_DISC]+=disc;
        x->yes[k][H_SWORDS]+=in_hand(&u,SWORDS); x->yes[k][H_BURN]+=in_hand(&u,DISCHARGE); x->yes[k][H_BOW]+=in_hand(&u,BOW);
        int d0=s.discards; turn(&s,1); disc|=s.discards>d0; } }
    early=was;
    for(int l=1;l<5;l++) if(h[l].n[0]>=1000) for(int k=0;k<4;k++){ printf("%d,%d,%d,%d,%ld,%d",t,post,early,l,h[l].n[0],k);
      for(int i=0;i<H_N;i++) printf(",%.4f",h[l].n[i]?(double)h[l].yes[k][i]/h[l].n[i]:0.0); printf("\n"); } }
  post=early=0;
}

static Cell all_, bypow[13], bylp[5][9], bylh[5][8], bypre[21];
int main(int argc,char**argv){
  long N=argc>1?atol(argv[1]):100000; uint64_t seed=argc>2?strtoull(argv[2],0,10):1; rs[0]=seed*0x9E3779B97F4A7C15ull+1; rs[1]=seed^0xD1B54A32D192ED03ull; for(int i=0;i<20;i++) rnd64();
  if(argc>3&&!strcmp(argv[3],"cards")){ have_cards(N); return 0; }
  printf("family,scenario,games,turns,avg_lands,avg_hand,avg_power"); for(int d=1;d<=20;d++) printf(",ge%d",d); printf(",discard,ragavan_hit,strip_mine,swords_in_hand,swords_castable,discharge_castable,bowmasters_castable,bowmasters_in_play\n");
  char key[160]; const int K=4;
  if(argc>3&&atoi(argv[3])){ trace=1; for(int g=0;g<atoi(argv[3]);g++){ S s; open_hand(&s); printf("--- game %d, on the draw\n",g+1); for(int j=0;j<4;j++){ printf("  turn %d\n",j+1); turn(&s,1); } } return 0; }
  /* B. set boards: nothing, each of its permanents, and every pair and trio of them */
  if(argc>3&&!strcmp(argv[3],"boards")){
    { int none[1]={-1}; for(int l=1;l<=4;l++) for(int h=1;h<=6;h++) for(int bl=0;bl<=(h==4);bl++) set_board("nothing",none,l,h,bl,N); }
    static const int all[8]={GUIDE,OCELOT,RAG,BOW,PEDDLER,RAPTOR,AJANI,BOMB}; char nm[120];
    /* nothing, singles and pairs again: keeping Swords up from now on, post-board, and with you having a blocker */
    for(int v=0;v<3;v++) for(int l=1;l<=4;l++){ hold=v==0; post=v==1; int none[1]={-1}; if(v<2) set_board("nothing",none,l,4,0,N);
      for(int a=0;a<8;a++){ int c[2]={all[a],-1}; if(v<2) set_board(NAME[all[a]],c,l,4,0,N);
        for(int b=a;b<8;b++){ if(a==b&&(all[a]==RAG||all[a]==AJANI||all[a]==BOMB)) continue; int e[3]={all[a],all[b],-1}; sprintf(nm,"%s + %s",NAME[all[a]],NAME[all[b]]); set_board(nm,e,l,4,v==2,N); } } }
    hold=post=0; if(argc>4) return 0;
    for(int a=0;a<8;a++) for(int l=1;l<=4;l++) for(int h=1;h<=6;h++) for(int bl=0;bl<=(h==4);bl++){ int c[2]={all[a],-1}; set_board(NAME[all[a]],c,l,h,bl,N); }
    for(int a=0;a<8;a++) for(int b=a;b<8;b++){ if(a==b&&(all[a]==RAG||all[a]==AJANI||all[a]==BOMB)) continue;
      int c[4]={all[a],all[b],-1,-1}; sprintf(nm,"%s + %s",NAME[all[a]],NAME[all[b]]); for(int l=1;l<=4;l++) for(int h=2;h<=6;h+=2) set_board(nm,c,l,h,0,N);
      for(int d=b+1;d<8;d++) if(a!=b){ int e[4]={all[a],all[b],all[d],-1}; sprintf(nm,"%s + %s + %s",NAME[all[a]],NAME[all[b]],NAME[all[d]]); for(int l=1;l<=4;l++) set_board(nm,e,l,4,0,N); } }
    return 0; }
  /* A. whole games: t turns of theirs, then Doomsday resolves, then up to 4 more */
  for(post=0;post<2;post++) for(hold=0;hold<2;hold++) for(int play=0;play<2;play++) for(int t=0;t<=4;t++){
    if(!play&&t==0&&0) continue;
    memset(&all_,0,sizeof all_); memset(bypow,0,sizeof bypow); memset(bylp,0,sizeof bylp); memset(bylh,0,sizeof bylh); memset(bypre,0,sizeof bypre);
    int detail=!post&&!hold; long M=detail?N:N/4;
    for(long g=0;g<M;g++){ S s; open_hand(&s); for(int j=0;j<t;j++) turn(&s,!(j==0&&play)); int pre=s.cum; if(t==0&&play==1) {}
      int p=power(&s); if(p>12) p=12; int l=s.nl>4?4:s.nl; int h=s.nh>7?7:s.nh; if(pre>20) pre=20;
      Cell*c[5]={&all_,&bypow[p],&bylp[l][p>8?8:p],&bylh[l][h],&bypre[pre]}; follow(&s,c,detail?5:1,K); }
    const char*pd=play?"play":"draw"; const char*pol=hold?"holds_swords":"taps_out";
    sprintf(key,"t=%d %s %s %s",t,pd,pol,post?"post":"g1"); out("game",key,&all_,K);
    if(!detail) continue;
    for(int p=0;p<13;p++){ sprintf(key,"t=%d %s power=%d",t,pd,p); out("game_power",key,&bypow[p],K); }
    for(int p=0;p<21;p++){ sprintf(key,"t=%d %s already_dealt=%d",t,pd,p); out("game_dealt",key,&bypre[p],K); }
    for(int l=0;l<5;l++){ for(int p=0;p<9;p++){ sprintf(key,"t=%d %s lands=%d power=%d",t,pd,l,p); out("game_lands_power",key,&bylp[l][p],K); }
      for(int h=0;h<8;h++){ sprintf(key,"t=%d %s lands=%d hand=%d",t,pd,l,h); out("game_lands_hand",key,&bylh[l][h],K); } }
  }
  post=hold=0;
  /* A2. the same games, but you dealt with their best one or two creatures before Doomsday, or have a blocker */
  for(int v=1;v<=3;v++) for(int play=0;play<2;play++) for(int t=1;t<=4;t++){ answered=v<3?v:0; blockers=v==3; memset(&all_,0,sizeof all_);
    for(long g=0;g<N/4;g++){ S s; open_hand(&s); int b=blockers; blockers=0; for(int j=0;j<t;j++) turn(&s,!(j==0&&play)); blockers=b; Cell*c[1]={&all_}; follow(&s,c,1,K); }
    sprintf(key,"t=%d %s %s",t,play?"play":"draw",v==1?"best creature answered":v==2?"best two answered":"you have a blocker"); out("game_answered",key,&all_,K); }
  answered=blockers=0;
  return 0;
}
