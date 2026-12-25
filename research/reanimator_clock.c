/* How fast does Dimir Reanimator kill a Doomsday player, and what is it holding? Plays the real list (metagame.py)
 * against someone who doesn't interact, and saves the full spread of damage, so any life total can be read off later.
 *
 *   gcc -O3 -march=native -o reanimator_clock reanimator_clock.c
 *   ./reanimator_clock 500000 20261225 > games.csv             whole games
 *   ./reanimator_clock 100000 20261226 boards > boards.csv     set boards
 *   ./reanimator_clock 500000 20261227 cards > reanimator_cards.csv    which cards they have for you
 *   ./reanimator_clock 1 7 5                                   print 5 games turn by turn
 *
 * What is played: lands with their colors, fetches, Entomb and Reanimate on Atraxa (7 a turn, and her cards), Deathrite
 * Shaman (mana from lands in graveyards, 2 a turn from instants and sorceries), Bowmasters' ping and Army, Hydroponics
 * Architect's Islands, Brainstorm, Ponder, Mystical Tutor and Treasure Cruise. Fatal Push, Force of Will and Daze stay in
 * hand. Each turn it also works out the most damage they could do by going all in. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

enum { ATRAXA, DRS, ARCH, BOW, PONDER, REAN, CRUISE, BRAIN, DAZE, ENTOMB, PUSH, FORCE, MYST, SCOLD,
       STRAND, MISTY, DELTA, POOL, ISLAND, SWAMP, SEWERS, GRAVE, STRIP, NCARDS };
enum { U = 1, B = 2, G = 4, ANY = 7, NEW = 64 };            /* NEW: Architect made this land an Island that draws a card */
enum { LIB = 0, HAND = 1, YARD = 2, PLAY = 3, ARMY = 50, DRAIN = 40 };
static const int COPIES[NCARDS] = {1,4,4,2,2,4,2,4,4,4,4,4,1,0, 1,4,4,1,1,1,1,4,3};   /* the main deck: 60 */
static const int MASK[NCARDS] = {[POOL]=U|G, [ISLAND]=U, [SWAMP]=B, [SEWERS]=U|B, [GRAVE]=U|B};
static const char*NAME[]={"Atraxa","Deathrite","Architect","Bowmasters","Ponder","Reanimate","Cruise","Brainstorm","Daze","Entomb","Push","Force","Mystical","Scolding","Strand","Misty","Delta","BreedingPool","Island","Swamp","Sewers","WateryGrave","StripMine"};
#define ID(c) ((c)&63)
#define LAND(c) (ID(c)>=STRAND)
#define FETCH(c) (ID(c)>=STRAND&&ID(c)<=DELTA)
#define MAXT 4
#define MAXD 25

typedef struct { int8_t kind, pow, sick; } Cr;
typedef struct {
  int8_t deck[64]; int top, n;                 /* the library */
  int8_t hand[40]; int nh;
  int8_t land[24]; int nl, tapped;             /* color masks; 0 = Strip Mine. tapped: the last one can't be used this turn */
  Cr cr[24]; int nc;
  int gyl, gys, gyc, atr;                      /* lands, instants and sorceries, other cards in graveyards; where Atraxa is */
  int life, cum, dd;                           /* dd: Doomsday has resolved */
  int8_t left[24]; int nleft;                  /* mana still open on your turn */
  int strips_seen;
} S;

static uint64_t rs[2];
static inline uint64_t rnd64(void){ uint64_t a=rs[0],b=rs[1]; rs[0]=b; a^=a<<23; rs[1]=a^b^(a>>17)^(b>>26); return rs[1]+b; }
static inline int rnd(int n){ return (int)(((rnd64()>>32)*(uint64_t)n)>>32); }
static int blockers = 0, hold = 0, post = 0, answered = 0, trace = 0, early = 0;

static void shuffle(S*s){ for(int i=s->n-1;i>s->top;i--){ int j=s->top+rnd(i-s->top+1); int8_t x=s->deck[i]; s->deck[i]=s->deck[j]; s->deck[j]=x; } }
static void add(S*s,int kind,int pow,int sick){ if(s->nc<24) s->cr[s->nc++]=(Cr){(int8_t)kind,(int8_t)pow,(int8_t)sick}; }
static int in_hand(S*s,int c){ int k=0; for(int i=0;i<s->nh;i++) k+=ID(s->hand[i])==c; return k; }
static int ready(S*s,int kind){ int k=0; for(int i=0;i<s->nc;i++) k+=s->cr[i].kind==kind&&!s->cr[i].sick; return k; }
static int has(S*s,int kind){ for(int i=0;i<s->nc;i++) if(s->cr[i].kind==kind) return i; return -1; }
static void draw(S*s){ if(s->top<s->n&&s->nh<40){ int c=s->deck[s->top++]; s->hand[s->nh++]=c; if(c==ATRAXA) s->atr=HAND; } }
static void lose(S*s,int i){ s->hand[i]=s->hand[--s->nh]; }
static void take(S*s,int c){ for(int i=0;i<s->nh;i++) if(ID(s->hand[i])==c){ lose(s,i); return; } }
static int yard(S*s){ return s->gyl+s->gys+s->gyc; }
static int missing(S*s){ int r=in_hand(s,REAN)>0, e=s->atr==YARD||(s->atr==LIB&&in_hand(s,ENTOMB)); return s->atr!=PLAY&&r!=e; }  /* one piece short */

/* How much they want a card in hand. self: it's already there. */
static double want(S*s,int card,int self){
  int c=ID(card), o=in_hand(s,c)-self;
  if(LAND(c)){ int l=s->nl-self; for(int i=0;i<s->nh;i++) l+=LAND(s->hand[i]); double v=l<1?9:l<2?7:l<3?4.5:l<4?2.5:1; if(c==STRIP) v*=0.45; if(FETCH(c)) v+=0.2; return v+(card&NEW?1.2:0); }
  switch(c){
    case REAN: return s->atr==PLAY?1:o?1.5:s->atr==YARD||in_hand(s,ENTOMB)?9:5.5;
    case ENTOMB: return s->atr!=LIB?0.2:o?1:in_hand(s,REAN)?9:5;
    case DRS: return 4.2-0.5*o; case ARCH: return 3.2-0.5*o; case BOW: return 3.8-0.5*o; case PONDER: return 3.1; case BRAIN: return 3.1;
    case CRUISE: return (yard(s)>=4?3.6:1.6)-o; case MYST: return missing(s)?5:2;
    case FORCE: return s->dd?(o?2:5):(o?1.5:3.4); case DAZE: return s->dd?(o?1.5:3):2.2-0.5*o; case PUSH: return (s->dd?2.2:1.8)-0.6*o;
    case SCOLD: return (s->dd?5:2)-1.5*o; }
  return 0;                                    /* Atraxa is no use in hand */
}
static int worst(S*s){ int w=0; double v=99; for(int i=0;i<s->nh;i++){ double x=want(s,s->hand[i],1); if(x<v){ v=x; w=i; } } return w; }

/* --- mana -------------------------------------------------------------------------------------- */
static int eaten = 0;                          /* lands Deathrites will exile for mana first, which Cruise then can't */
static int pips(S*s,int c,int*p){
  switch(c){ case DRS: p[0]=B|G; return 1; case REAN: case ENTOMB: case PUSH: case DRAIN: p[0]=B; return 1;
    case ARCH: case PONDER: case BRAIN: case MYST: case SCOLD: p[0]=U; return 1; case BOW: p[0]=B; p[1]=0; return 2;
    case CRUISE: { int g=7-(yard(s)-eaten); if(g<0) g=0; p[0]=U; for(int i=0;i<g;i++) p[1+i]=0; return 1+g; } }
  return 99;
}
static unsigned assign(const int*p,int np,int i,const int8_t*src,int ns,unsigned used){   /* the sources used, or 0 */
  if(i==np) return used|1u<<31;
  for(int k=0;k<ns;k++) if(!(used>>k&1)&&(p[i]==0||(src[k]&p[i]))){ unsigned u=assign(p,np,i+1,src,ns,used|1u<<k); if(u) return u; }
  return 0;
}
static unsigned pay(S*s,const int*cards,int n,const int8_t*src,int ns,int reserve){
  int p[20],np=0; if(reserve) p[np++]=B;
  for(int pass=0;pass<2;pass++) for(int i=0;i<n;i++){ int q[8],m=pips(s,cards[i],q); if(m>8) return 0; for(int j=0;j<m;j++) if((q[j]!=0)==(pass==0)){ if(np>=20) return 0; p[np++]=q[j]; } }
  return np<=ns?assign(p,np,0,src,ns,0):0;
}
static int bits(int m){ return (m&1)+(m>>1&1)+(m>>2&1); }
static int sources(S*s,int8_t*src){ int n=0; for(int i=0;i<s->nl;i++){ if(i==s->nl-1&&s->tapped) continue; src[n++]=s->land[i]; }
  for(int i=1;i<n;i++) for(int j=i;j>0&&bits(src[j])<bits(src[j-1]);j--){ int8_t t=src[j]; src[j]=src[j-1]; src[j-1]=t; }   /* spend the plainest lands first */
  return n; }

/* --- cards ------------------------------------------------------------------------------------- */
static void put_back(S*s){ int w=worst(s); int8_t c=s->hand[w]; lose(s,w); if(c==ATRAXA) s->atr=LIB; s->deck[--s->top]=c; }
static void brainstorm(S*s){ for(int i=0;i<3;i++) draw(s); s->gys++;
  if(s->nh<2) return;
  put_back(s); put_back(s);
  if(s->top+1<s->n&&want(s,s->deck[s->top],0)<want(s,s->deck[s->top+1],0)){ int8_t t=s->deck[s->top]; s->deck[s->top]=s->deck[s->top+1]; s->deck[s->top+1]=t; } }
static void ponder(S*s){ s->gys++; int m=s->n-s->top<3?s->n-s->top:3;
  for(int i=0;i<m;i++) for(int j=i+1;j<m;j++) if(want(s,s->deck[s->top+j],0)>want(s,s->deck[s->top+i],0)){ int8_t t=s->deck[s->top+i]; s->deck[s->top+i]=s->deck[s->top+j]; s->deck[s->top+j]=t; }
  if(m&&want(s,s->deck[s->top],0)<3) shuffle(s);
  draw(s); }
static int find(S*s,int c){ for(int i=s->top;i<s->n;i++) if(ID(s->deck[i])==c) return i; return -1; }
static void entomb(S*s){ s->gys++; int i=find(s,ATRAXA); if(i>=0){ s->deck[i]=s->deck[--s->n]; s->atr=YARD; } shuffle(s); }
static void mystical(S*s){ s->gys++; int c=in_hand(s,REAN)?ENTOMB:REAN, i=find(s,c); if(i<0) i=find(s,BRAIN); if(i<0) return;
  int8_t x=s->deck[i]; s->deck[i]=s->deck[s->n-1]; s->n--; shuffle(s); s->deck[--s->top]=x; }
static void atraxa(S*s){                        /* she shows ten cards: they keep the best creature, instant, sorcery and land */
  s->gys++; s->life-=7; s->atr=PLAY; add(s,ATRAXA,7,1);
  int m=s->n-s->top<10?s->n-s->top:10, best[4]={-1,-1,-1,-1}; double v[4]={-1,-1,-1,-1};
  for(int i=0;i<m;i++){ int c=ID(s->deck[s->top+i]); int t=LAND(c)?3:c<=BOW?0:c==PONDER||c==REAN||c==CRUISE?2:1; double x=want(s,s->deck[s->top+i],0); if(x>v[t]){ v[t]=x; best[t]=s->top+i; } }
  int8_t keep[4],rest[10]; int k=0,r=0; for(int i=0;i<m;i++){ int at=s->top+i; if(at==best[0]||at==best[1]||at==best[2]||at==best[3]) keep[k++]=s->deck[at]; else rest[r++]=s->deck[at]; }
  int n=s->n-s->top-m; memmove(s->deck+s->top,s->deck+s->top+m,n); s->n=s->top+n; for(int i=0;i<r;i++) s->deck[s->n++]=rest[i];   /* the rest go to the bottom */
  for(int i=0;i<k;i++) if(s->nh<40) s->hand[s->nh++]=keep[i];
}
static void cruise(S*s){ int d=yard(s); if(d>7) d=7; int x=s->gyc<d?s->gyc:d; s->gyc-=x; d-=x; x=s->gyl<d?s->gyl:d; s->gyl-=x; d-=x; s->gys-=d; if(s->gys<0) s->gys=0; s->gys++; for(int i=0;i<3;i++) draw(s); }

/* --- lands -------------------------------------------------------------------------------------- */
static double land_value(S*s,int card){
  int c=ID(card), m=MASK[c]|(card&NEW?U:0), have=0, black=0; for(int i=0;i<s->nl;i++){ have|=s->land[i]; black+=(s->land[i]&B)!=0; }
  double v=1; if((m&U)&&!(have&U)) v+=3; if((m&B)&&!black) v+=3.2; else if((m&B)&&black<2) v+=1;
  if((m&G)&&!(have&G)&&(have&U)&&black&&(has(s,DRS)>=0||in_hand(s,DRS))) v+=1.2;      /* green lets Deathrite exile creatures */
  if(c==SEWERS) v-=s->nl>=3?0.3:1.2;
  if(c==STRIP) v=0.3;
  if(c==GRAVE||c==POOL) v-=0.2;
  return v+(card&NEW?1.5:0);
}
static int reach(S*s,int fetch,double*val){    /* the best land this fetch can find: its place in the library */
  int at=-1; double bv=-1; for(int i=s->top;i<s->n;i++){ int c=s->deck[i]; if(!LAND(c)) continue; int k=ID(c);
    int ok=(c&NEW)||k==POOL||k==ISLAND||k==SEWERS||k==GRAVE||(k==SWAMP&&fetch==DELTA); if(!ok) continue; double v=land_value(s,c); if(v>bv){ bv=v; at=i; } }
  *val=bv; return at; }
static void enter_land(S*s,int card){
  int c=ID(card); s->land[s->nl++]=MASK[c]|(card&NEW?U:0); s->tapped=c==SEWERS; if(c==STRIP) s->strips_seen++;
  if((c==GRAVE||c==POOL)&&s->life>2) s->life-=2;
  if(c==SEWERS&&s->top<s->n&&(ID(s->deck[s->top])==ATRAXA||want(s,s->deck[s->top],0)<2.5)){ int x=s->deck[s->top++]; if(x==ATRAXA) s->atr=YARD; else if(LAND(x)) s->gyl++; else if(ID(x)>=PONDER) s->gys++; else s->gyc++; }
  if(card&NEW) draw(s);
}
static void play_land(S*s){
  s->tapped=0;
  if(early&&s->nl>=1&&in_hand(s,STRIP)){ take(s,STRIP); s->gyl+=2; return; }     /* used on you, not kept as a land */
  int bi=-1; double bv=-1; for(int i=0;i<s->nh;i++){ int c=s->hand[i]; if(!LAND(c)) continue; double v; if(FETCH(c)){ if(reach(s,ID(c),&v)<0) v=0.1; else v+=0.3; if(c&NEW) v+=1; } else v=land_value(s,c); if(v>bv){ bv=v; bi=i; } }
  if(bi<0) return;
  int c=s->hand[bi]; lose(s,bi);
  if(FETCH(c)){ if(c&NEW) draw(s); double v; int at=reach(s,ID(c),&v); s->gyl++; s->life--; if(at<0) return; int x=s->deck[at]; s->deck[at]=s->deck[--s->n]; shuffle(s); enter_land(s,x); }
  else enter_land(s,c);
}

/* --- choosing what to cast ----------------------------------------------------------------------- */
typedef struct { int best[10],nb,mana; double val; } Pick;
static double value(S*s,int c){
  double dig=missing(s)?0.8:0; int o;
  switch(c){ case REAN: return 14; case ENTOMB: if(!in_hand(s,REAN)) return 0.3; { int more=0; for(int i=0;i<s->nh;i++) more|=LAND(s->hand[i]); return s->nl>=2||more?1.5:5; }
    case DRAIN: return s->dd?1.2:0.9; case DRS: o=has(s,DRS)>=0; return 2.4-0.4*o; case ARCH: return 1.7; case BOW: return 3.3;
    case PONDER: return 1.1+dig; case BRAIN: return 0.9+dig; case CRUISE: return 2.6; case MYST: return missing(s)?1.6:0.1; }
  return 0;
}
static void search(S*s,const int*opt,int no,int i,int*cur,int n,double v,const int8_t*src,int ns,int reserve,Pick*P,int mana){
  if(v>P->val){ P->val=v; P->nb=n; P->mana=mana; memcpy(P->best,cur,sizeof(int)*n); }
  for(int k=i;k<no&&n<7;k++){
    int c=opt[k]; if(k>i&&opt[k-1]==c) continue;                      /* the same card again */
    if(c==REAN){ int ok=s->atr==YARD; for(int j=0;j<n;j++){ ok|=cur[j]==ENTOMB; if(cur[j]==REAN) ok=0; } if(!ok) continue; }
    cur[n]=c; if(!pay(s,cur,n+1,src,ns,reserve)) continue;
    int same=0; for(int j=0;j<n;j++) same|=cur[j]==c;
    double x=value(s,c); if(c==ENTOMB&&same) continue; if(c==MYST&&same) continue; if(c==REAN) for(int j=0;j<n;j++) if(cur[j]==ENTOMB) x+=1;
    search(s,opt,no,k+1,cur,n+1,v+x-0.02,src,ns,reserve,P,mana);
  }
}
/* The best set of plays with this mana. nd: Deathrites that can still tap, for mana (a land in a graveyard) or a drain. */
static Pick plan(S*s,const int8_t*src,int ns,int nd){
  int opt[48],no=0,cur[10]; Pick P={.val=0}; static const int order[]={ENTOMB,REAN,BOW,CRUISE,DRS,ARCH,PONDER,BRAIN,MYST};
  int drains=nd<s->gys?nd:s->gys; for(int i=0;i<drains;i++) opt[no++]=DRAIN;
  for(unsigned o=0;o<sizeof order/sizeof*order;o++){ int c=order[o]; if(c==ENTOMB&&s->atr!=LIB) continue; if(c==REAN&&(s->life<=7||s->atr==PLAY||s->atr==HAND)) continue;
    for(int i=0;i<s->nh;i++) if(s->hand[i]==c&&no<40) opt[no++]=c; }
  for(int j=0;j<=nd&&j<=s->gyl;j++){ int8_t z[32]; memcpy(z,src,ns); for(int i=0;i<j;i++) z[ns+i]=ANY;
    int skip=drains-(nd-j); if(skip<0) skip=0; if(skip>drains) skip=drains;                        /* those Deathrites are making mana */
    eaten=j; search(s,opt+skip,no-skip,0,cur,0,-1.0*j,z,ns+j,hold&&in_hand(s,PUSH),&P,j); eaten=0; }
  return P;
}
static void spend(int8_t*src,int*ns,unsigned used){ int n=0; for(int i=0;i<*ns;i++) if(!(used>>i&1)) src[n++]=src[i]; *ns=n; }
static void tap(S*s){ for(int i=0;i<s->nc;i++) if(s->cr[i].kind==DRS&&!s->cr[i].sick){ s->cr[i].sick=2; return; } }  /* 2: tapped this turn */

/* The most damage they could do this turn with what they have, going all in */
static int attack(S*s){ int d=0,top=0; for(int i=0;i<s->nc;i++) if(!s->cr[i].sick){ d+=s->cr[i].pow; if(s->cr[i].kind!=ARCH&&s->cr[i].kind!=ATRAXA&&s->cr[i].pow>top) top=s->cr[i].pow; }
  return blockers?d-top:d; }
static int allin(S*s,const int8_t*src,int ns){
  int black=0; for(int i=0;i<ns;i++) black+=(src[i]&B)!=0;
  int nd=ready(s,DRS), best=0, bow=in_hand(s,BOW);
  for(int j=0;j<=nd&&j<=s->gyl;j++) for(int d=0;d<=nd-j&&d<=s->gys&&d<=black+j;d++){
    int left=ns+j-d, b=black+j-d, p=left/2; if(p>b) p=b; if(p>bow) p=bow; int tapped=0; for(int i=0;i<s->nc&&tapped<j+d;i++) if(s->cr[i].kind==DRS&&!s->cr[i].sick){ s->cr[i].sick=9; tapped++; }
    int x=attack(s)+2*d+p; for(int i=0;i<s->nc;i++) if(s->cr[i].sick==9) s->cr[i].sick=0; if(x>best) best=x; }
  return best;
}
static void show(S*s,const char*what){ if(!trace) return; printf("   %-22s hand:",what); for(int i=0;i<s->nh;i++) printf(" %s%s",NAME[ID(s->hand[i])],s->hand[i]&NEW?"+":""); printf(" | lands"); for(int i=0;i<s->nl;i++) printf(" %d%s",s->land[i],i==s->nl-1&&s->tapped?"(tapped)":"");
  printf(" | board"); for(int i=0;i<s->nc;i++) printf(" %s(%d)%s",s->cr[i].kind==ARMY?"Army":NAME[s->cr[i].kind],s->cr[i].pow,s->cr[i].sick?"*":""); printf(" | yard %d lands %d spells%s | their life %d, dealt %d\n",s->gyl,s->gys,s->atr==YARD?" Atraxa":"",s->life,s->cum); }

static void end_step(S*s){                      /* your end step: instants with the mana they left open */
  for(int go=0;go<3;go++){ int c=-1,m; if(s->atr==LIB&&in_hand(s,ENTOMB)&&in_hand(s,REAN)) c=ENTOMB; else if(missing(s)&&in_hand(s,MYST)&&(in_hand(s,REAN)?find(s,ENTOMB):find(s,REAN))>=0) c=MYST; else if(missing(s)&&in_hand(s,BRAIN)) c=BRAIN;
    if(c<0) return;
    m=c==ENTOMB?B:U; int k=-1; for(int i=0;i<s->nleft;i++) if(s->left[i]&m){ k=i; break; } if(k<0) return;
    spend(s->left,&s->nleft,1u<<k); take(s,c); if(c==ENTOMB) entomb(s); else if(c==MYST) mystical(s); else brainstorm(s); if(trace) printf("   your end step: %s\n",NAME[c]); } }

/* One turn. Returns the most damage they could have dealt in total by the end of it, going all in. */
static int turn(S*s,int drawit){
  end_step(s);
  for(int i=0;i<s->nc;i++) s->cr[i].sick=0;
  if(drawit) draw(s);
  show(s,"draws");
  int8_t src[32]; int ns; s->tapped=0;
  /* Brainstorm before cracking a fetch, to shuffle the two worst cards away */
  int fetch=0; for(int i=0;i<s->nh;i++) fetch|=FETCH(s->hand[i]);
  int combo=s->atr!=PLAY&&in_hand(s,REAN)&&(s->atr==YARD||(s->atr==LIB&&in_hand(s,ENTOMB)));
  int paid=-1; if(fetch&&!combo&&in_hand(s,BRAIN)&&s->nl>=1){ ns=sources(s,src); for(int i=0;i<ns;i++) if(src[i]&U){ paid=src[i]; break; } if(paid>=0){ take(s,BRAIN); brainstorm(s); show(s,"Brainstorm, then land"); } }
  play_land(s);
  ns=sources(s,src); if(paid>=0) for(int i=0;i<ns;i++) if(src[i]==paid){ spend(src,&ns,1u<<i); break; }
  int start=s->cum, best=s->cum+allin(s,src,ns), nd=ready(s,DRS);
  show(s,"land");
  for(int go=0;go<12;go++){
    Pick P=plan(s,src,ns,nd); if(!P.nb) break;
    if(P.mana){ for(int j=0;j<P.mana;j++){ src[ns++]=ANY; tap(s); s->gyl--; nd--; } }                 /* Deathrites tap for mana */
    int first=-1; static const int early_first[]={PONDER,BRAIN,CRUISE,ENTOMB,REAN};                     /* see new cards before choosing the rest */
    for(unsigned o=0;o<5&&first<0;o++) for(int i=0;i<P.nb;i++) if(P.best[i]==early_first[o]){ first=i; break; }
    for(int i=0;i<P.nb;i++) if(P.best[i]==REAN&&s->atr==YARD) first=i;
    if(first<0) first=0;
    int c=P.best[first], rest[10], nr=0; for(int i=0;i<P.nb;i++) if(i!=first) rest[nr++]=P.best[i];
    int all[10]; all[0]=c; memcpy(all+1,rest,sizeof(int)*nr);
    /* pay for this one in a way that leaves the others castable */
    unsigned use=0, any=pay(s,&c,1,src,ns,0); if(!any) break;
    if(c==CRUISE||c==BOW){ use=any; int q[8],m=pips(s,c,q); if(m==1) use=any; }
    else { int q[8]; pips(s,c,q); for(int k=0;k<ns&&!use;k++) if(src[k]&q[0]){ int8_t z[32]; int zn=ns; memcpy(z,src,ns); spend(z,&zn,1u<<k); if(!nr||pay(s,rest,nr,z,zn,hold&&in_hand(s,PUSH))) use=1u<<k; } if(!use) use=any; }
    spend(src,&ns,use&0x7fffffffu);
    if(c==DRAIN){ tap(s); nd--; s->gys--; s->cum+=2; }
    else { take(s,c); switch(c){ case DRS: add(s,DRS,1,1); break; case ARCH: add(s,ARCH,1,1); break;
        case BOW: { s->cum++; add(s,BOW,1,1); int a=has(s,ARMY); if(a>=0) s->cr[a].pow++; else add(s,ARMY,1,1); break; }
        case PONDER: ponder(s); break; case BRAIN: brainstorm(s); break; case CRUISE: cruise(s); break; case ENTOMB: entomb(s); break; case REAN: atraxa(s); break; case MYST: mystical(s); break; } }
    show(s,c==DRAIN?"Deathrite drain":NAME[c]);
  }
  int d=attack(s); s->cum+=d;
  for(int i=0;i<s->nc;i++) if(!s->cr[i].sick){ if(s->cr[i].kind==ATRAXA) s->life+=7;
    if(s->cr[i].kind==ARCH){ int l[64],k=0; for(int j=s->top;j<s->n;j++) if(LAND(s->deck[j])) l[k++]=j; if(k) s->deck[l[rnd(k)]]|=NEW; } }
  memcpy(s->left,src,ns); s->nleft=ns;
  if(s->cum>best) best=s->cum;
  while(s->nh>7){ int w=worst(s); int c=s->hand[w]; lose(s,w); if(c==ATRAXA) s->atr=YARD; else if(LAND(c)) s->gyl++; else if(ID(c)>=PONDER) s->gys++; else s->gyc++; }
  if(trace){ printf("   attack for %d. %d this turn, %d in total, %d if they'd gone all in\n",d,s->cum-start,s->cum,best); show(s,"end"); }
  return best;
}
static int power(S*s){ int p=0; for(int i=0;i<s->nc;i++) p+=s->cr[i].pow; return p; }

static void new_deck(S*s){
  memset(s,0,sizeof*s); s->life=20; int c[NCARDS]; memcpy(c,COPIES,sizeof c);
  if(post){ c[PUSH]=0; c[CRUISE]=0; c[SCOLD]=4; c[BOW]=4; }         /* post-board: Stern Scolding and Bowmasters for Fatal Push and Cruise */
  for(int k=0;k<NCARDS;k++) for(int i=0;i<c[k];i++) s->deck[s->n++]=k;
  shuffle(s);
}
static int keepable(S*s,int size){
  int l=0,col=0,cheap=0,play=0; for(int i=0;i<s->nh;i++){ int c=s->hand[i]; if(LAND(c)){ l++; col+=c!=STRIP; } else { cheap+=c==DRS||c==ARCH||c==PONDER||c==BRAIN; play+=c==DRS||c==ARCH||c==PONDER||c==BRAIN||c==BOW; } }
  if(in_hand(s,ENTOMB)&&in_hand(s,REAN)) play++;
  if(size<=5) return 1;
  return col>=1&&play>=1&&l<=4&&(l>=2||cheap>=2);
}
static void open_hand(S*s){
  for(int size=7;;size--){ new_deck(s); for(int i=0;i<7;i++) draw(s);
    if(keepable(s,size)){ while(s->nh>size){ int w=worst(s); int8_t c=s->hand[w]; lose(s,w); if(c==ATRAXA) s->atr=LIB; s->deck[s->n++]=c; } return; } }
}

/* --- what gets counted ------------------------------------------------------------------------- */
typedef struct { long n; long hist[MAXT][MAXD]; double lands,hand,pow; long atraxa[MAXT],drs[MAXT]; } Cell;
static void follow(S*s,Cell**cells,int nc,int K){
  static const int order[]={DRS,BOW,ARCH,ARMY};
  for(int a=0;a<answered;a++) for(int o=0;o<4;o++){ int i=has(s,order[o]); if(i>=0){ s->cr[i]=s->cr[--s->nc]; break; } }
  s->cum=0; s->dd=1; s->gys++;                                      /* your Doomsday is in your graveyard: food for a drain */
  for(int i=0;i<nc;i++){ cells[i]->n++; cells[i]->lands+=s->nl; cells[i]->hand+=s->nh; cells[i]->pow+=power(s); }
  int best=0; for(int k=0;k<K;k++){ int b=turn(s,1); if(b>best) best=b; int h=best>=MAXD?MAXD-1:best;
    for(int i=0;i<nc;i++){ Cell*c=cells[i]; c->hist[k][h]++; c->atraxa[k]+=s->atr==PLAY; c->drs[k]+=has(s,DRS)>=0; } }
}
static void out(const char*fam,const char*key,Cell*c,int K){
  if(c->n<400) return;
  for(int k=0;k<K;k++){ printf("%s,%s,%ld,%d,%.2f,%.2f,%.2f",fam,key,c->n,k+1,c->lands/c->n,c->hand/c->n,c->pow/c->n);
    long cum=0; for(int d=MAXD-1;d>0;d--){ cum+=c->hist[k][d]; c->hist[k][d]=cum; } for(int d=1;d<=20;d++) printf(",%.4f",(double)c->hist[k][d]/c->n);
    printf(",%.4f,%.4f\n",(double)c->atraxa[k]/c->n,(double)c->drs[k]/c->n); }
}

/* A set board: these permanents, ready to attack, random cards in hand, and graveyards from real games with that many lands. */
typedef struct { int8_t l,s,c,a; } Yard;
static Yard yards[5][4096];
static void real_yards(void){
  int n[5]={0}; int h=hold,p=post,b=blockers; hold=blockers=0;
  while(n[1]<4096||n[2]<4096||n[3]<4096||n[4]<4096){ S s; open_hand(&s); int play=rnd(2); for(int j=0;j<4;j++){ turn(&s,!(j==0&&play)); int l=s.nl>4?4:s.nl; if(l>=1&&l>=j&&s.atr!=PLAY&&n[l]<4096) yards[l][n[l]++]=(Yard){s.gyl,s.gys,s.gyc,s.atr==YARD}; } }
  hold=h; post=p; blockers=b; }
static void set_board(const char*name,const int*cards,int l,int h,int bl,long M){
  static Cell c1; char key[160]; memset(&c1,0,sizeof c1);
  for(long g=0;g<M;g++){ S s; new_deck(&s);
    static const int took[4]={GRAVE,GRAVE,POOL,SEWERS};
    for(int i=0;i<l;i++){ s.land[s.nl++]=MASK[took[i]]; for(int j=0;j<s.n;j++) if(s.deck[j]==took[i]){ s.deck[j]=s.deck[--s.n]; break; } }
    for(int i=0;cards[i]>=0;i++){ for(int j=0;j<s.n;j++) if(s.deck[j]==cards[i]){ s.deck[j]=s.deck[--s.n]; break; }
      if(cards[i]==ATRAXA){ s.atr=PLAY; add(&s,ATRAXA,7,0); } else { add(&s,cards[i],1,0); if(cards[i]==BOW){ int a=has(&s,ARMY); if(a>=0) s.cr[a].pow++; else add(&s,ARMY,1,0); } } }
    Yard y=yards[l][rnd(4096)]; s.gyl=y.l; s.gys=y.s; s.gyc=y.c;
    if(y.a&&s.atr!=PLAY){ int i=find(&s,ATRAXA); s.deck[i]=s.deck[--s.n]; s.atr=YARD; }
    shuffle(&s); for(int i=0;i<h;i++) draw(&s);
    s.life=17; blockers=bl; Cell*c[1]={&c1}; follow(&s,c,1,4); blockers=0; }
  if(hold||post){ sprintf(key,"%s lands=%d hand=%d %s",name,l,h,hold?"holds_push":"post"); out("board_variant",key,&c1,4); return; }
  if(bl&&cards[0]>=0&&cards[1]>=0){ sprintf(key,"%s lands=%d hand=%d blocker",name,l,h); out("board_variant",key,&c1,4); return; }
  sprintf(key,"%s lands=%d hand=%d blockers=%d",name,l,h,bl); out("board",key,&c1,4);
}

/* --- which cards they have for you ------------------------------------------------------------------
 * Normal games until Doomsday resolves. Then: what they could use on you now (0 turns), and after each turn you give them.
 * Strip Mine and Reanimate (on an Oracle in your graveyard) count once they've had one chance at it; the rest have to be in
 * hand on the last of those turns. Games where Atraxa is already in play are left out: you'd see her.
 * The "late" columns only count games where they couldn't have stopped Doomsday itself with Force of Will or Daze. */
enum { H_STRIP, H_FORCE, H_DAZE, H_PUSH, H_BOW, H_REAN, H_SCOLD, H_GREEN, H_LFORCE, H_LDAZE, H_N };
typedef struct { long n,late; long yes[4][H_N]; } Have;
static int blue(S*s){ int k=0; for(int i=0;i<s->nh;i++){ int c=ID(s->hand[i]); k+=c==ATRAXA||c==ARCH||c==PONDER||c==CRUISE||c==BRAIN||c==DAZE||c==FORCE||c==MYST||c==SCOLD; } return k; }
static int color(S*s,int m){ for(int i=0;i<s->nl;i++) if(s->land[i]&m) return 1; return 0; }
static void look(S*s,int*h){
  h[H_FORCE]=in_hand(s,FORCE)&&blue(s)>=2; h[H_DAZE]=in_hand(s,DAZE)&&color(s,U); h[H_PUSH]=in_hand(s,PUSH)&&color(s,B); h[H_BOW]=in_hand(s,BOW)>0;
  h[H_SCOLD]=in_hand(s,SCOLD)&&color(s,U); h[H_GREEN]=has(s,DRS)>=0&&color(s,G); }
static void have_cards(long N){
  static const char*NM[H_N]={"strip_mine","force","daze","push","bowmasters","reanimate","scolding","deathrite_with_green","force_late","daze_late"};
  printf("turns_had,post,strips_early,lands,games,turns_given,late_games"); for(int i=0;i<H_N;i++) printf(",%s",NM[i]); printf("\n");
  for(post=0;post<2;post++) for(int was=0;was<2;was++) for(int t=1;t<=4;t++){
    static Have h[5]; memset(h,0,sizeof h);
    for(long g=0;g<N;g++){ S s; early=was; open_hand(&s); int play=g&1; for(int j=0;j<t;j++) turn(&s,!(j==0&&play));
      if(s.atr==PLAY) continue;
      Have*x=&h[s.nl>4?4:s.nl]; early=0; s.dd=1; s.gys++; int a[H_N]={0},strip=0,rean=0; look(&s,a); int late=!a[H_FORCE]&&!a[H_DAZE]; x->n++; x->late+=late;
      for(int k=0;k<4;k++){
        if(k){ S u; memcpy(&u,&s,sizeof(S)); end_step(&u); draw(&u); strip|=in_hand(&u,STRIP); play_land(&u); rean|=in_hand(&u,REAN)&&color(&u,B)&&!(u.tapped&&u.nl==1); turn(&s,1); look(&s,a); }
        for(int i=0;i<H_LFORCE;i++) x->yes[k][i]+=i==H_STRIP?strip:i==H_REAN?rean:a[i];
        if(late){ x->yes[k][H_LFORCE]+=a[H_FORCE]; x->yes[k][H_LDAZE]+=a[H_DAZE]; } } }
    for(int l=1;l<5;l++) if(h[l].n>=1000) for(int k=0;k<4;k++){ printf("%d,%d,%d,%d,%ld,%d,%ld",t,post,was,l,h[l].n,k,h[l].late);
      for(int i=0;i<H_N;i++) printf(",%.4f",(double)h[l].yes[k][i]/(i>=H_LFORCE?h[l].late:h[l].n));
      printf("\n"); } }
  post=early=0;
}

static Cell all_, bypow[13], bylp[5][9], bylh[5][8], out_;
int main(int argc,char**argv){
  long N=argc>1?atol(argv[1]):100000; uint64_t seed=argc>2?strtoull(argv[2],0,10):1; rs[0]=seed*0x9E3779B97F4A7C15ull+1; rs[1]=seed^0xD1B54A32D192ED03ull; for(int i=0;i<20;i++) rnd64();
  { int k=0; for(int i=0;i<NCARDS;i++) k+=COPIES[i]; if(k!=60){ fprintf(stderr,"the deck has %d cards\n",k); return 1; } }
  if(argc>3&&!strcmp(argv[3],"cards")){ have_cards(N); return 0; }
  if(argc>3&&atoi(argv[3])){ trace=1; for(int g=0;g<atoi(argv[3]);g++){ S s; trace=0; open_hand(&s); trace=1; printf("--- game %d, on the draw\n",g+1); for(int j=0;j<5;j++){ printf("  turn %d%s\n",j+1,j==2?" (Doomsday has resolved)":""); if(j==2){ s.dd=1; s.gys++; s.cum=0; } turn(&s,1); } } return 0; }
  printf("family,scenario,games,turns,avg_lands,avg_hand,avg_power"); for(int d=1;d<=20;d++) printf(",ge%d",d); printf(",atraxa_in_play,deathrite_in_play\n");
  char key[160]; const int K=4;
  /* B. set boards: nothing, and every one, two or three of its creatures */
  if(argc>3&&!strcmp(argv[3],"boards")){
    static const int all[4]={DRS,ARCH,BOW,ATRAXA}, most[4]={2,2,2,1}; char nm[120];
    real_yards();
    for(int v=0;v<4;v++){ hold=v==1; post=v==2;
      for(int l=1;l<=4;l++) for(int a=-1;a<4;a++) for(int b=a;b<4;b++) for(int c=b;c<4;c++){
        /* a, b, c in order; -1 = no card */
        int e[4]={-1,-1,-1,-1},n=0,cnt[4]={0}; int x[3]={a,b,c}; for(int i=0;i<3;i++) if(x[i]>=0){ e[n++]=all[x[i]]; cnt[x[i]]++; }
        int ok=1; for(int i=0;i<4;i++) ok&=cnt[i]<=most[i]; if(!ok) continue;
        if(!n) sprintf(nm,"nothing"); else { nm[0]=0; for(int i=0;i<n;i++){ if(i) strcat(nm," + "); strcat(nm,NAME[e[i]]); } }
        if(v==0) for(int h=n<2?1:n<3?2:4;h<=(n<3?6:4);h+=n<2?1:2) set_board(nm,e,l,h,0,N);
        else if(v<3){ if(n<3) set_board(nm,e,l,4,0,N); }
        else if(n<3) set_board(nm,e,l,4,1,N); } }
    return 0; }
  /* A. whole games: t turns of theirs, then Doomsday resolves, then up to 4 more. Atraxa already in play is counted apart. */
  for(post=0;post<2;post++) for(hold=0;hold<2;hold++) for(int play=0;play<2;play++) for(int t=0;t<=4;t++){
    memset(&all_,0,sizeof all_); memset(&out_,0,sizeof out_); memset(bypow,0,sizeof bypow); memset(bylp,0,sizeof bylp); memset(bylh,0,sizeof bylh);
    int detail=!post&&!hold; long M=detail?N:N/4;
    for(long g=0;g<M;g++){ S s; open_hand(&s); for(int j=0;j<t;j++) turn(&s,!(j==0&&play));
      int p=power(&s); if(p>12) p=12; int l=s.nl>4?4:s.nl; int h=s.nh>7?7:s.nh;
      if(s.atr==PLAY){ Cell*c[1]={&out_}; follow(&s,c,1,K); continue; }
      Cell*c[4]={&all_,&bypow[p],&bylp[l][p>8?8:p],&bylh[l][h]}; follow(&s,c,detail?4:1,K); }
    const char*pd=play?"play":"draw"; const char*pol=hold?"holds_push":"taps_out";
    sprintf(key,"t=%d %s %s %s",t,pd,pol,post?"post":"g1"); out("game",key,&all_,K); out("game_atraxa_out",key,&out_,K);
    if(!detail) continue;
    for(int p=0;p<13;p++){ sprintf(key,"t=%d %s power=%d",t,pd,p); out("game_power",key,&bypow[p],K); }
    for(int l=0;l<5;l++){ for(int p=0;p<9;p++){ sprintf(key,"t=%d %s lands=%d power=%d",t,pd,l,p); out("game_lands_power",key,&bylp[l][p],K); }
      for(int h=0;h<8;h++){ sprintf(key,"t=%d %s lands=%d hand=%d",t,pd,l,h); out("game_lands_hand",key,&bylh[l][h],K); } }
  }
  post=hold=0;
  /* A2. the same games, but you dealt with their best one or two creatures before Doomsday, or have a blocker */
  for(int v=1;v<=3;v++) for(int play=0;play<2;play++) for(int t=1;t<=4;t++){ memset(&all_,0,sizeof all_);
    for(long g=0;g<N/4;g++){ S s; answered=blockers=0; open_hand(&s); for(int j=0;j<t;j++) turn(&s,!(j==0&&play)); if(s.atr==PLAY) continue; answered=v<3?v:0; blockers=v==3; Cell*c[1]={&all_}; follow(&s,c,1,K); }
    answered=blockers=0;
    sprintf(key,"t=%d %s %s",t,play?"play":"draw",v==1?"best creature answered":v==2?"best two answered":"you have a blocker"); out("game_answered",key,&all_,K); }
  return 0;
}
