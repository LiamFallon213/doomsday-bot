#include <type_traits>
/* Liam's Doomsday deck, post-board, against the blue decks: real games with both sides playing. For sideboard questions.
 *
 *   clang++ -O3 -march=native -std=c++17 -o /tmp/duel/duel research/duel.cpp
 *   /tmp/duel/duel "Dimir Reanimator" veil 2000 1 [wait=0.35] [force=1] [defend=1] [first=1] [watch]
 *
 * clock.cpp plays them (their list, boarding, mulligans and turns). This file plays you, and everything they do on your turn.
 * You decide when to go by playing the rest of the game out many times against hands they could have. You never see their real hand. */
#define main clock_main
#include "clock.cpp"
#ifdef _WIN32
#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#define NOGDI
namespace win { extern "C" { __declspec(dllimport) void *__stdcall GetModuleHandleA(const char *); __declspec(dllimport) void *__stdcall GetProcAddress(void *, const char *); __declspec(dllimport) void *__stdcall GetCurrentProcess(); } }
/* Windows 11 moves a program whose window is hidden to the slow cores, to save power. Ask it not to. */
static void full_speed() { struct { unsigned long version, control, state; } p = {1, 1, 0}; typedef int(__stdcall * Set)(void *, int, void *, unsigned long); void *k = win::GetModuleHandleA("kernel32.dll"); Set f = k ? (Set)win::GetProcAddress(k, "SetProcessInformation") : 0; if (f) f(win::GetCurrentProcess(), 4, &p, sizeof p); }
#endif
#undef main

enum My : u8 { mDRS, mOracle, mDT, mDD, mPonder, mCruise, mUnearth, mBS, mConsider, mRitual, mDaze, mFoW, mMyst, mScour, mMox, mTS, mVeil, mBauble, mCarpet, mLurrus, mVamp, mNarco, mIoK, mDuress, mPush, mPierce, mLorien, mDig, mBlank, mRiddler, mFrog, mSent,
  mPool, mCavern, mSlick, mStrand, mDelta, mTarn, mSwamp, mSewers, mGrave, mRiver, mTomb, mCata, mIsle, mSaga, NMY };
static const char *NAME[NMY] = {"Deathrite", "Oracle", "Demonic Tutor", "Doomsday", "Ponder", "Treasure Cruise", "Unearth", "Brainstorm", "Consider", "Dark Ritual", "Daze", "Force of Will", "Mystical Tutor", "Thought Scour", "Chrome Mox", "Thoughtseize", "Veil", "Vexing Bauble", "Carpet", "Lurrus", "Vampiric Tutor", "Narcomoeba", "Inquisition", "Duress", "Fatal Push", "Spell Pierce", "Lorien Revealed", "Dig Through Time", "Blank", "Quantum Riddler", "Psychic Frog", "Jace's Sentinel",
  "Breeding Pool", "Cavern", "Darkslick Shores", "Flooded Strand", "Polluted Delta", "Scalding Tarn", "Swamp", "Undercity Sewers", "Watery Grave", "Underground River", "Overgrown Tomb", "Verdant Catacombs", "Island", "Jace's Saga"};
/* Names for a changed list: none/Mox-1/Narco+1 */
static const char *CODE[NMY] = {"DRS", "Oracle", "DT", "DD", "Ponder", "Cruise", "Unearth", "BS", "Consider", "Ritual", "Daze", "FoW", "Myst", "Scour", "Mox", "TS", "Veil", "Bauble", "Carpet", "Lurrus", "Vamp", "Narco", "IoK", "Duress", "Push", "Pierce", "Lorien", "Dig", "Blank", "Riddler", "Frog", "Sentinel", "Pool", "Cavern", "Slick", "Strand", "Delta", "Tarn", "Swamp", "Sewers", "Grave", "River", "Tomb", "Cata", "Island", "Saga"};
static const int COL[NMY] = {B | G, U, B, B, U, U, B, U, U, B, U, U, U, U, 0, B, G, 0, G, B, B, U, B, B, B, U, U, U, 0, U, U | B, U};      /* Lurrus is white-black hybrid */
static bool land_(int c) { return c >= mPool; }
static bool fetch_(int c) { return c == mStrand || c == mDelta || c == mTarn || c == mCata; }
static bool finds(int f, int c) { return c == mGrave || c == mPool || c == mSewers || ((c == mSwamp || c == mTomb) && (f == mDelta || f == mCata)) || (c == mIsle && f != mCata); }   /* Tarn and Strand need an Island (or Mountain, or Plains) */
static bool greenland(int c) { return c == mPool || c == mTomb; }
static int NPITCH = 1;
static bool blue_(int c) { return COL[c] & U && !land_(c) && (c != mNarco || NPITCH); }
static bool instsorc(int c) { return !land_(c) && c != mDRS && c != mOracle && c != mMox && c != mBauble && c != mCarpet && c != mLurrus && c != mNarco && c != mBlank && c != mRiddler && c != mFrog && c != mSent; }
static bool creature_(int c) { return c == mDRS || c == mOracle || c == mLurrus || c == mNarco || c == mRiddler || c == mFrog || c == mSent; }

struct MP { u8 mask, res; };                                 /* one mana to pay: a color or 0, and whether it's for a creature */
struct MS { u8 mask, kind, res, i; };                        /* a source: 0 land, 1 Mox, 2 Deathrite, 3 floating */
struct Me {
  u8 lib[64]; int n;                                         /* the top card is lib[n-1] */
  u8 hand[24]; int nh;
  u8 land[14], ltap[14], lore[14]; int nl;                   /* lore: how many of Jace's Saga's chapters it has had (it keeps the abilities it gained) */
  u8 mox[6], mtap[6]; int nm;
  u8 dsick[5], dtap[5]; int nd;
  u8 fl[40]; int nf;                                         /* floating mana, by color */
  int sent, ssick, satk, jace, jused, jev;                   /* Jace's Sentinels, and the Jace token's loyalty. jused: activated this turn. jev: he was there this turn, so they can't block the Sentinels */
  int bauble, btap, carpet, lurrus, recast;                  /* Lurrus: 0 companion zone, 1 hand, 2 in play, 3 gone. recast: used this turn */
  u8 gy[NMY]; int gyl;
  int rexnow, life, turn, top, cp, lazy, lazyc, lazyf, narco, frog, fcnt, fsick, fatk, ridd, rperm, rex, lsick, latk, ratk, rsick, chal, ptax, moon, sea, cathar, owe; bool landed, veiled, theycast, dd; int storm;
};
struct Par { double wait = 0.35, safe = 0, dthr = 3, fthr = 3.5, fpit = 9; double force = 1; int defend = 1, bfirst = 0; double late = 0, adapt = 0.5; int lurrus = 1, anyveil = 0; int blank = 0, cblank = 0; double gland = 5.5, vval = 4.5;
  /* what they do. dz: how often they Daze your set-up spells. fd: how often they Force a tutor or Lurrus. pf: how often they counter Scour rather than wait for Unearth. bait: Daze when you can pay, to drain you
   * before a Force. kill: destroy or bounce Bauble (2: only while holding a free counterspell). hate: board in more cards that do. fc: how often they Force Carpet. disc: discard takes 0 your best card, 1 Doomsday first, 2 protection first.
   * yours. vhold: keep green up for Veil while you set up. sea: Force or Daze Harbinger of the Seas. swamp: how much more you want the basic against it. bhold: Bauble 0 as soon as you can, 1 only on the turn you go for Doomsday, 2 the same but only while you hold a Force you can use */
  double dz = 0.5, fd = 0.3, pf = 0.5, fc = 0; int bait = 1, kill = 1, hate = 0, disc = 0, vhold = 0, game1 = 0, sea = 1; double swamp = 0; int bhold = 0, chump = 1, moxe = 1, sb = 0, jp = 1, sgs = 1;  double sgl = 2.5, sval = 3.6, jwaste = 4.5; int shock = 1, bsr = 2, bsf = 0, bsd = 1, bsl = 1, bsm = 0, bsh = 1, fight_ = 3, dspare = 1, nblock = 1, npile = 1, npitch = 1; int gwhen = 1; } P;   /* gland: how much you want a green land for Veil. gwhen: only once you have this many black sources. vval: how much you want Veil */   /* adapt: how often they hold up mana to pay for Daze or Force of Negation once your Bauble is out */
static bool talk = false, bits_ = false;
/* What happened, counted in real games only (not in the ones you imagine) */
static int imagine = 0; static uint64_t dream[2] = {5, 7};
enum { A_BCAST, A_BFREE, A_BFREE_LET, A_BSTOP, A_BRES, A_BKILL, A_BCRACKRESP, A_DISC, A_DISC_BOUT, A_DISC_VEIL, A_DISC_TOOK, A_DDB, A_DDB_OK, A_DDB_LET, A_BSEEN, A_BUSED, A_DDC, A_DDC_LET, A_BUST, A_VIH, A_VIH_G, A_VCAST, A_VRES, NA };
static long STOP_[NCARDS]; static char HOW; static bool SAW, USED;   /* what stopped Doomsday, and how the game ended */
static const char *ANAME[NA] = {"Bauble cast", "...while they had a free counterspell", "......and they let it resolve", "...countered", "...resolved", "Bauble destroyed or bounced on their turn", "...you cracked it in response", "discard spells aimed at you", "...with your Bauble out", "...stopped by Veil", "cards you discarded", "Doomsday cast with Bauble out", "...resolved", "...resolved though they could have stopped it", "games where you had Bauble by your last turn before Doomsday or the end", "...and cast it", "Doomsday cast without Bauble out", "...resolved though they could have stopped it", "Bauble removed in response on your turn", "Doomsday countered with Veil still in hand", "...because you had no green mana", "Veil cast to protect a spell", "...resolved"};
static long AU[NA]; static void au(int i, int k = 1) { if (!imagine) AU[i] += k; }
#define SAY(...) do { if (talk) printf(__VA_ARGS__); } while (0)
static u16 KNOWN[24]; static int nknown = 0;                  /* cards you've seen in their hand */
static std::vector<Src> om;                                  /* the mana they left up */
static int ctr_used = 0;
static struct { long resolved, tries, countered, baub, baubres, veil, veilres, crack, lurr, had, stuck; } ST; static long UP_[4][3][2]; static long OPEN[2][2]; static bool opened;   /* had: Doomsdays you cast with Veil in hand. stuck: those that got countered without you ever casting it */
static int P_card = mVeil;
static double F01() { return rnd(1 << 20) / double(1 << 20); }

/* ------------------------------------------------------------------ your cards */
static int have(const Me &m, int c) { int k = 0; for (int i = 0; i < m.nh; i++) k += m.hand[i] == c; return k; }
static void lose(Me &m, int c) { for (int i = 0; i < m.nh; i++) if (m.hand[i] == c) { m.hand[i] = m.hand[--m.nh]; return; } }
static void yard(Me &m, int c) { m.gy[c]++; if (land_(c)) m.gyl++; }
static void mill(Me &m) { if (!m.n) return; int c = m.lib[--m.n]; if (m.top) m.top--; if (c == mNarco) m.narco++; else yard(m, c); }   /* Narcomoeba comes into play from there */
static int ygsize(const Me &m) { int k = 0; for (int i = 0; i < NMY; i++) k += m.gy[i]; return k; }
static int left_in(const Me &m, int c) { int k = 0; for (int i = 0; i < m.n; i++) k += m.lib[i] == c; return k; }
static void mix(Me &m) { for (int i = m.n - 1; i > 0; i--) std::swap(m.lib[i], m.lib[rnd(i + 1)]); m.top = 0; }
static bool fetch_out(Me &m, int c) { for (int i = 0; i < m.n; i++) if (m.lib[i] == c) { memmove(m.lib + i, m.lib + i + 1, m.n - i - 1); m.n--; return true; } return false; }
static bool deckout;
/* extra: not your draw for the turn, so Bowmasters sees it */
static int draw1(Me &m, S &s, bool extra = true) {
  if (!m.n) { deckout = true; return -1; } int c = m.lib[--m.n]; if (m.nh < 24) m.hand[m.nh++] = c; if (m.top) m.top--;
  if (extra && in_play(s, Orcish_Bowmasters)) { m.life -= in_play(s, Orcish_Bowmasters); army(s); } if (extra && in_play(s, Sheoldred_the_Apocalypse)) m.life -= 2; return c; }
/* One instruction to draw k cards. With Quantum Riddler in play and one card or fewer in hand, it's one more. */
static int riddle(const Me &m, int k) { return k + ((m.ridd || m.rperm) && m.nh <= 1); }
static void drawk(Me &m, S &s, int k) { k = riddle(m, k); while (k-- > 0) draw1(m, s); }
static bool nullrod(const Me &m, const S &s) { return m.bauble || in_play(s, Vexing_Bauble); }   /* a Vexing Bauble is out: nobody's free spells work */

/* ------------------------------------------------------------------ your mana */
static int lmask(int c) { switch (c) { case mPool: return U | G; case mSlick: case mSewers: case mGrave: case mRiver: return U | B; case mTomb: return B | G; case mSwamp: return B; case mCavern: return ANY; case mIsle: case mSaga: return U; } return 0; }
static int sources(const Me &m, const S &s, MS *o) {
  int k = 0; bool sea = in_play(s, Harbinger_of_the_Seas);
  for (int i = 0; i < m.nf; i++) o[k++] = {m.fl[i], 3, 0, (u8)i};
  for (int i = 0; i < m.nl; i++) if (!m.ltap[i]) { int c = m.land[i]; if (m.owe == i + 1 && m.life <= 2) continue; if (c == mSaga && !m.lore[i] && !sea && !m.moon) continue; if (c == mSaga && m.lore[i] && m.moon && !sea) { o[k++] = {U | R, 0, 0, (u8)i}; continue; } if (sea && c != mSwamp) o[k++] = {U, 0, 0, (u8)i}; else if (m.moon && c != mSwamp && c != mIsle) o[k++] = {R, 0, 0, (u8)i}; else if (c == mCavern) o[k++] = {ANY, 0, 1, (u8)i}; else o[k++] = {(u8)lmask(c), 0, 0, (u8)i}; }
  for (int i = 0; i < m.nm; i++) if (!m.mtap[i]) o[k++] = {m.mox[i], 1, 0, (u8)i};
  int y = m.gyl; for (int i = 0; i < s.ngy; i++) y += is(s.gy[i], LAND);
  for (int i = 0; i < m.nd; i++) if (!m.dtap[i] && !m.dsick[i] && y > 0) { y--; o[k++] = {ANY - C, 2, 0, (u8)i}; }
  auto key = [&](const MS &a) { return (a.kind == 0 && m.owe == a.i + 1 ? 35 : 0) + (a.kind == 0 && m.land[a.i] == mSaga && m.lore[a.i] >= 2 ? 15 : 0) + (a.kind == 3 ? 0 : a.kind == 2 ? 40 : 10) + (a.res ? 0 : bits(a.mask)); };
  int ky[80]; for (int i = 0; i < k; i++) ky[i] = key(o[i]);
  for (int i = 1; i < k; i++) { MS x = o[i]; int q = ky[i], j = i; for (; j && ky[j - 1] > q; j--) o[j] = o[j - 1], ky[j] = ky[j - 1]; o[j] = x; ky[j] = q; }
  return k; }
static int count_sources(const Me &m, const S &s) {          /* how many sources() would find */
  int k = m.nf, d = 0; for (int i = 0; i < m.nl; i++) k += !m.ltap[i] && !(m.owe == i + 1 && m.life <= 2); for (int i = 0; i < m.nm; i++) k += !m.mtap[i]; for (int i = 0; i < m.nd; i++) d += !m.dtap[i] && !m.dsick[i];
  if (d) { int y = m.gyl; for (int i = 0; i < s.ngy && y < d; i++) y += is(s.gy[i], LAND); k += std::min(y, d); } return k; }
static int gives(const MS &a, const MP &p) { int k = a.res && !p.res ? C : a.mask; return p.mask ? k & p.mask : 1; }
static bool match(const MS *o, int k, const MP *p, int np, int i, uint64_t used, u8 *use) {
  if (i == np) return true; int seen = -1;
  for (int j = 0; j < k; j++) if (!(used >> j & 1) && gives(o[j], p[i])) { int key = o[j].mask | o[j].res << 8 | (o[j].kind == 3) << 9; if (key == seen) continue; seen = key; use[i] = j; if (match(o, k, p, np, i + 1, used | 1ull << j, use)) return true; }
  return false; }
struct Cost { MP a[34]; int n = 0; Cost() {} Cost(std::initializer_list<MP> l) { for (auto &x : l) a[n++] = x; } Cost(int k, MP x) { for (; n < k && n < 34; n++) a[n] = x; } Cost(const MP *b, const MP *e) { while (b < e) a[n++] = *b++; } Cost(const Cost &o) : n(o.n) { memcpy(a, o.a, n * sizeof(MP)); } Cost &operator=(const Cost &o) { n = o.n; memcpy(a, o.a, n * sizeof(MP)); return *this; }
  void push_back(MP x) { if (n < 34) a[n++] = x; } void pop_back() { n--; } bool empty() const { return !n; } size_t size() const { return n; } const MP *begin() const { return a; } const MP *end() const { return a + n; } const MP &operator[](int i) const { return a[i]; } void add(const Cost &o, int k) { for (int i = 0; i < k; i++) push_back(o.a[i]); } };
static bool affordable(const Me &m, const S &s, const Cost &c, uint64_t *used = nullptr, int pay = -1) {
  if (c.empty()) return true; int np = c.size(); if (np > 20 || np > count_sources(m, s)) return false; MS o[80]; int k = sources(m, s, o);
  MP p[20]; int at_[20], q = 0; for (int pass = 0; pass < 2; pass++) for (int i = 0; i < np; i++) if ((c[i].mask != 0) == !pass) { p[q] = c[i]; at_[q++] = i; }
  u8 use[20]; if (!match(o, k, p, np, 0, 0, use)) return false;
  if (used) { *used = 0; for (int i = 0; i < np; i++) if (at_[i] < (pay < 0 ? np : pay)) *used |= 1ull << use[i]; }
  return true; }
static bool pay_up(Me &m, S &s, Cost c, const Cost &keep = {}, bool plan = false) {   /* keep: mana you'd like to have left, most important first */
  int np = c.size(); uint64_t used = 0; Cost all = c; size_t kept = keep.size(); bool ok = false;
  for (;; kept--) { all = c; all.add(keep, kept); if (affordable(m, s, all, &used, np)) { ok = true; break; } if (!kept) break; }
  if (!ok) return false; if (!np) return true;
  MS o[80]; int k = sources(m, s, o); u8 fl[40]; int nf = 0, eaten = 0; bool gone_[40] = {0};
  for (int i = 0; i < k; i++) if (used >> i & 1) { if (o[i].kind == 0) { m.ltap[o[i].i] = 1; if (m.owe == o[i].i + 1) { m.life -= 2; m.owe = 0; if (!plan) SAY("      (2 life for %s)\n", NAME[m.land[o[i].i]]); } if (m.land[o[i].i] == mRiver && !in_play(s, Harbinger_of_the_Seas)) m.life--; } else if (o[i].kind == 1) m.mtap[o[i].i] = 1; else if (o[i].kind == 3) gone_[o[i].i] = true;
      else { m.dtap[o[i].i] = 1; bool did = false; if (plan) { int l = 0; for (int j = 0; j < s.ngy && l <= eaten; j++) l += is(s.gy[j], LAND); if (l > eaten) { eaten++; did = true; } } else for (int j = 0; j < s.ngy && !did; j++) if (is(s.gy[j], LAND)) { unbury(s, j); did = true; }   /* theirs first. plan: don't touch their side, you're only thinking */
        for (int c2 : {mSaga, mStrand, mTarn, mDelta, mSwamp, mSlick, mSewers, mCata, mRiver, mGrave, mCavern, mTomb, mPool}) if (!did && m.gy[c2]) { m.gy[c2]--; m.gyl--; did = true; } } }
  for (int i = 0; i < m.nf; i++) if (!gone_[i]) fl[nf++] = m.fl[i]; memcpy(m.fl, fl, nf); m.nf = nf; return true; }
static int spare(const Me &m, const S &s) { return count_sources(m, s); }
/* Chalice of the Void on one, and Anointed Peacekeeper naming Doomsday */
static bool one_drop(int c) { switch (c) { case mDRS: case mPonder: case mUnearth: case mBS: case mConsider: case mRitual: case mMyst: case mScour: case mTS: case mVeil: case mBauble: case mCarpet: case mVamp: case mIoK: case mDuress: case mPush: case mPierce: return true; } return false; }
static Cost cost_of(const Me &m, int c) {
  if (m.chal && one_drop(c)) return Cost(30, MP{0, 0}); if (m.ptax && c == mDD) return {{B, 0}, {B, 0}, {B, 0}, {0, 0}, {0, 0}};
  switch (c) { case mDRS: return {{B | G, 1}}; case mNarco: case mRiddler: return {{U, 1}, {0, 1}}; case mVamp: case mIoK: case mDuress: case mPush: return {{B, 0}}; case mFrog: return {{U, 0}, {B, 0}}; case mSent: return {{U, 1}, {0, 1}}; case mPierce: return {{U, 0}}; case mLorien: return {{0, 0}}; case mBlank: return Cost(30, MP{0, 0}); case mDig: { Cost k = {{U, 0}, {U, 0}}; for (int i = ygsize(m); i < 6; i++) k.push_back({0, 0}); return k; } case mOracle: return {{U, 1}, {U, 1}}; case mDT: return {{B, 0}, {0, 0}}; case mDD: return {{B, 0}, {B, 0}, {B, 0}};
    case mPonder: case mBS: case mConsider: case mMyst: case mScour: return {{U, 0}}; case mUnearth: case mRitual: case mTS: return {{B, 0}}; case mVeil: if (P.blank) return Cost(30, MP{0, 0}); if (P.anyveil) return {{0, 0}}; return {{G, 0}}; case mCarpet: if (P.cblank) return Cost(30, MP{0, 0}); return {{G, 0}}; case mBauble: if (P.blank) return Cost(30, MP{0, 0}); return {{0, 0}};
    case mLurrus: return {{W | B, 1}, {W | B, 1}, {0, 1}}; case mCruise: { Cost k = {{U, 0}}; for (int i = ygsize(m); i < 7; i++) k.push_back({0, 0}); return k; } }
  return {}; }
static Cost operator+(Cost a, const Cost &b) { a.add(b, b.n); return a; }

/* ------------------------------------------------------------------ how much you want a card */
static int blacks(const Me &m) { int k = 0; for (int i = 0; i < m.nl; i++) k += (lmask(m.land[i]) & B) && m.land[i] != mCavern; for (int i = 0; i < m.nm; i++) k += (m.mox[i] & B) != 0; return k + (m.nd > 0); }
static bool green(const Me &m, bool hand = true) { if (P.anyveil) return true; for (int i = 0; i < m.nl; i++) if (greenland(m.land[i])) return true; for (int i = 0; i < m.nm; i++) if (m.mox[i] & G) return true; if (m.nd || m.carpet) return true;
  if (hand) for (int i = 0; i < m.nh; i++) if (greenland(m.hand[i]) || (fetch_(m.hand[i]) && (left_in(m, mPool) || (finds(m.hand[i], mTomb) && left_in(m, mTomb))))) return true; return false; }
/* A fetchland you haven't needed yet this turn may as well still be uncracked: it can still find Breeding Pool, for Veil on their turn (Liam) */
static bool lazy_pool(const Me &m) { int i = m.lazy - 1; return i >= 0 && i < m.nl && m.land[i] == m.lazyc && !m.ltap[i] && (left_in(m, mPool) || (finds(m.lazyf, mTomb) && left_in(m, mTomb))); }
static bool veil_ready(const Me &m, const S &s) { return have(m, mVeil) && (affordable(m, s, {{G, 0}}) || lazy_pool(m)); }
static void go_green(Me &m, S &s) { if (affordable(m, s, {{G, 0}}) || !lazy_pool(m)) return; int i = m.lazy - 1; int gl = finds(m.lazyf, mTomb) && left_in(m, mTomb) ? mTomb : mPool; fetch_out(m, gl); m.lib[m.n++] = m.land[i]; if (m.land[i] == mSwamp) m.life -= 2; m.land[i] = gl; mix(m); m.lazy = 0; SAY("    you crack the fetch for a green land\n"); }
static int isles(const S &s) { int k = 0; for (int i = 0; i < s.nl; i++) k += (F[ID(s.land[i])].kinds & U) || (s.land[i] & NEW) || in_play(s, Harbinger_of_the_Seas); return k; }
static double value(const Me &m, const S &s, int c, bool inhand) {     /* inhand: it's one of the cards in your hand already */
  int k = have(m, c) - inhand; bool rdy = have(m, mDD) - (inhand && c == mDD) > 0, dead = nullrod(m, s) || have(m, mBauble);
  if (land_(c)) { int L = m.nl; for (int i = 0; i < m.nh; i++) L += land_(m.hand[i]); L -= inhand; double v = L < 1 ? 11 : L < 2 ? 9 : L == 2 ? 6 : L == 3 ? 3.4 : 1; if (c == mCavern) v -= 2; if (c == mSwamp) v -= 0.6; if (c == mIsle) v -= 1; if (c == mSaga) v = std::max(v - (L < 2 ? 3 : 0.5), 3.0); if (c == mPool) v += (have(m, mVeil) || have(m, mCarpet)) && blacks(m) ? 1 : -1; if (fetch_(c)) v += 0.4; return v; }
  switch (c) {
    case mDD: return k ? 2.2 : 10; case mDT: return rdy ? 3 : 8.2; case mMyst: return rdy || have(m, mDT) ? 3 : 7.4;
    case mRitual: return blacks(m) + 2 * k < 3 ? 6.6 : 2.8;
    case mMox: return nullrod(m, s) ? 0.2 : m.nl < 3 ? 4.6 : 2.5;
    case mDRS: return m.turn <= 3 ? 6 : 3.4; case mPonder: return 4.6; case mBS: return 4.7; case mConsider: return 3.9; case mScour: return rdy ? 4.6 : 3.4; case mCruise: return ygsize(m) >= 5 ? 5 : 1.6;
    case mFoW: return dead ? 0.8 : k ? 4 : 7; case mDaze: return dead ? 0.5 : k ? 2 : m.turn <= 4 ? 4.2 : 2.4;
    case mVeil: return (k ? 3 : P.vval) * (green(m) ? 1 : 0.55); case mBauble: return k || m.bauble ? 2.4 : 7;
    case mTS: return 5; case mVamp: return rdy || have(m, mDT) ? 3.6 : 8; case mNarco: return 0.7; case mFrog: return k || m.frog ? 3.2 : m.nl >= 1 ? 5.1 : 4; case mSent: return 3; case mBlank: return 0.05; case mRiddler: return k ? 2.4 : m.nl >= 2 ? 4.2 : 3.2; case mIoK: return 4.6; case mDuress: return 4.4; case mPush: return 2.6; case mPierce: return k ? 2.4 : 4.4; case mLorien: { int L = m.nl; for (int i = 0; i < m.nh; i++) L += land_(m.hand[i]); return L < 2 ? 7.5 : L == 2 ? 4.8 : 2.6; } case mDig: return ygsize(m) >= 5 ? 5.2 : 1.4;
    case mCarpet: return k || m.carpet ? 0.3 : isles(s) || m.turn < 2 ? 4.2 : 2; case mOracle: return 0.4; case mUnearth: return 0.6; case mLurrus: return 5; }
  return 1; }
static int least_mine(const Me &m, const S &s, bool (*ok)(int) = nullptr, int not_ = -1) { int w = -1; double v = 99; bool skip = false; for (int i = 0; i < m.nh; i++) { int c = m.hand[i]; if (ok && !ok(c)) continue; if (c == not_ && !skip) { skip = true; continue; } double x = value(m, s, c, true); if (x < v) { v = x; w = c; } } return w; }

/* ------------------------------------------------------------------ what they can do on your turn */
static bool omana(int mask, int generic, bool spend_) {      /* from the mana they left up */
  std::vector<int> u; auto grab_ = [&](int k) { for (size_t i = 0; i < om.size(); i++) if ((!k || om[i].mask & k) && std::find(u.begin(), u.end(), (int)i) == u.end()) { u.push_back(i); return true; } return false; };
  for (int b = 0; b < mask; b++) if (!grab_(U)) return false;
  for (int b = 0; b < generic; b++) if (!grab_(0)) return false;
  if (spend_) { std::sort(u.rbegin(), u.rend()); for (int i : u) om.erase(om.begin() + i); } return true; }
static bool ocolor(int color, int generic, bool spend_) {
  int a = -1; for (size_t i = 0; i < om.size(); i++) if (om[i].mask & color) { a = i; break; } if (a < 0 || (int)om.size() < 1 + generic) return false;
  if (spend_) { om.erase(om.begin() + a); om.erase(om.begin(), om.begin() + generic); } return true; }
static int island(const S &s) { int b = -1; for (int i = 0; i < s.nl; i++) if ((F[ID(s.land[i])].kinds & U) || (s.land[i] & NEW)) { if (b < 0 || bits(F[ID(s.land[i])].mask) < bits(F[ID(s.land[b])].mask)) b = i; } return b; }
static void they_lose(S &s, int c) { take(s, c); bury(s, c); for (int i = 0; i < nknown; i++) if (KNOWN[i] == c) { KNOWN[i] = KNOWN[--nknown]; break; } }
static void pitch(S &s, int color) { int w = -1; double v = 99; for (int i = 0; i < s.nh; i++) { int c = ID(s.hand[i]); if (!(F[c].color & color)) continue; double x = want(s, c, 1); for (int k : COUNTERS) if (k == c) x += 4; if (c == Harbinger_of_the_Seas && !in_play(s, Harbinger_of_the_Seas)) x += 6; if (x < v) { v = x; w = i; } } if (w >= 0) { int c = ID(s.hand[w]); drop(s, w); for (int i = 0; i < nknown; i++) if (KNOWN[i] == c) { KNOWN[i] = KNOWN[--nknown]; break; } } }
static int copies(const S &s, int c) { int k = 0; for (int i = 0; i < s.nh; i++) k += ID(s.hand[i]) == c; return k; }
static bool pitchable_but(const S &s, int c) { int k = 0; for (int i = 0; i < s.nh; i++) k += (F[ID(s.hand[i])].color & U) != 0; return k >= 3; }   /* after also using a Daze */
struct Ans { int c; int tax; bool free; };                   /* a counterspell, and what you'd have to pay to get past it (99: you can't) */
/* The counterspell they'd use on this spell, cheapest first. to: how much mana you have for a tax */
static Ans counter_for(const S &s, const Me &m, int spell, int to, bool mainly = true) {
  if (m.veiled || (spell == mOracle && false)) return {-1, 0, false};
  bool cr = creature_(spell), is_ = instsorc(spell), nofree = nullrod(m, s) && !(in_hand(s, Stifle) && omana(1, 0, false)); (void)mainly;
  if (in_hand(s, Daze) && to < 1) { bool fr = !nofree && island(s) >= 0, paid = omana(1, 1, false); if (fr || paid) return {Daze, 1, fr && !(paid && nullrod(m, s))}; }
  if (P.bait && in_hand(s, Daze) && to >= 1 && to <= 2 && !nullrod(m, s) && island(s) >= 0 && (spell == mDD || spell == mUnearth || spell == mBauble || spell == mOracle)) { bool more = (in_hand(s, Force_of_Will) && pitchable_but(s, Force_of_Will)) || (!cr && in_hand(s, Force_of_Negation) && pitchable_but(s, Force_of_Negation)) || copies(s, Daze) > to; if (more) return {Daze, 1, true}; }
  if (!cr && in_hand(s, Sink_into_Stupor) && ocolor(U, 2, false)) return {Sink_into_Stupor, 99, false};
  if (!cr && in_hand(s, Spell_Pierce) && to < 2 && omana(1, 0, false)) return {Spell_Pierce, 2, false};
  if (is_ && in_hand(s, Flusterstorm) && to < 1 + m.storm && omana(1, 0, false)) return {Flusterstorm, 1 + m.storm, false};
  if (cr && spell != mRiddler && in_hand(s, Stern_Scolding) && omana(1, 0, false)) return {Stern_Scolding, 99, false};
  if (!cr && in_hand(s, Force_of_Negation)) { if (omana(2, 1, false)) return {Force_of_Negation, 99, false}; if (!nofree && pitchable(s, Force_of_Negation, U)) return {Force_of_Negation, 99, true}; }
  if (in_hand(s, Force_of_Will)) { if (omana(2, 3, false)) return {Force_of_Will, 99, false}; if (!nofree && pitchable(s, Force_of_Will, U)) return {Force_of_Will, 99, true}; }
  return {-1, 0, false}; }
static void they_cast(S &s, Me &m, Ans a) {
  ctr_used++; m.theycast = true; m.storm++; s.spells++;
  if (a.free && nullrod(m, s)) { they_lose(s, Stifle); omana(1, 0, true); SAY("      they Stifle the Bauble trigger\n"); }
  if (a.free && a.c == Daze) { int i = island(s); u16 l = s.land[i]; s.land[i] = s.land[--s.nl]; if ((int)om.size() > s.nl) om.pop_back(); they_lose(s, Daze); s.hand[s.nh++] = ID(l); }
  else if (a.free) { they_lose(s, a.c); pitch(s, U); if (a.c == Force_of_Will) s.life--; }
  else if (a.c == Sink_into_Stupor) { ocolor(U, 2, true); they_lose(s, a.c); }
  else { omana(a.c == Force_of_Will || a.c == Force_of_Negation ? 2 : 1, a.c == Force_of_Will ? 3 : a.c == Force_of_Negation || a.c == Daze ? 1 : 0, true); they_lose(s, a.c); }
  SAY("      they answer with %s%s\n", F[a.c].name, a.free ? "" : " (paid for)"); }

static bool fight(S &s, Me &m, int spell, const Cost &keep, int depth = 0, double will = 1);
static const struct { u16 c; int mana, color; bool instant, bounce; } BUST[] = {{Shattering_Spree, 1, R, false, false}, {Prismatic_Ending, 1, W, false, false}, {Boomerang_Basics, 1, U, false, true}, {Into_the_Flood_Maw, 1, U, true, true}, {Abrade, 2, R, true, false},
  {Meltdown, 2, R, false, false}, {Repeal, 2, U, true, true}, {Molten_Collapse, 2, R, false, false}, {Engineered_Explosives, 3, 0, false, false}, {Wrath_of_the_Skies, 3, W, false, false}, {Sink_into_Stupor, 3, U, true, true}};
static bool free_counter(const S &s, bool cr) { return (in_hand(s, Daze) && island(s) >= 0) || (in_hand(s, Force_of_Will) && pitchable(s, Force_of_Will, U)) || (!cr && in_hand(s, Force_of_Negation) && pitchable(s, Force_of_Negation, U)); }
static void lose_bauble(S &s, Me &m, bool bounce) {           /* you can crack it in response for a card */
  if (!m.btap && affordable(m, s, {{0, 0}}) && !(bounce && !m.dd && have(m, mDD) == 0 && false)) { pay_up(m, s, {{0, 0}}); m.bauble--; m.gy[mBauble]++; au(A_BCRACKRESP); SAY("      you crack it in response\n"); draw1(m, s); return; }
  m.bauble--; if (bounce) m.hand[m.nh++] = mBauble; else m.gy[mBauble]++; }
static void lift(Me &m, int i) { m.nl--; if (m.owe == i + 1) m.owe = 0; else if (m.owe == m.nl + 1) m.owe = i + 1; m.land[i] = m.land[m.nl]; m.ltap[i] = m.ltap[m.nl]; m.lore[i] = m.lore[m.nl]; }      /* it leaves the battlefield */
static int my_island(const Me &m) { int b = -1; for (int i = 0; i < m.nl; i++) { int c = m.land[i]; if (c == mGrave || c == mPool || c == mSewers || c == mIsle) if (b < 0 || (m.ltap[i] && !m.ltap[b])) b = i; } return b; }
/* Beat a spell of theirs: the counterspell on your spell, or removal on Oracle. veil: would Veil of Summer do it */
static bool answer(S &s, Me &m, const Cost &keep, int depth, bool veil, bool all) {
  if (veil && have(m, mVeil) && affordable(m, s, cost_of(m, mVeil))) { pay_up(m, s, cost_of(m, mVeil)); lose(m, mVeil); m.storm++; ST.veil++; au(A_VCAST); USED |= !imagine && P_card == mVeil; SAY("      you cast Veil of Summer\n");
    if (fight(s, m, mVeil, keep, depth + 1)) { ST.veilres++; au(A_VRES); m.veiled = true; yard(m, mVeil); if (m.theycast) draw1(m, s); return true; } yard(m, mVeil); }
  if (!all) return false;
  if (have(m, mPierce) && om.size() < 2 && affordable(m, s, cost_of(m, mPierce))) { pay_up(m, s, cost_of(m, mPierce), keep); lose(m, mPierce); m.storm++; yard(m, mPierce); SAY("      you Spell Pierce it\n"); if (fight(s, m, mPierce, keep, depth + 1)) return true; }
  if (nullrod(m, s)) return false;
  if (have(m, mDaze) && om.empty() && my_island(m) >= 0) { int i = my_island(m); lose(m, mDaze); m.storm++; u8 l = m.land[i]; lift(m, i); m.hand[m.nh++] = l; yard(m, mDaze); SAY("      you Daze it\n"); if (fight(s, m, mDaze, keep, depth + 1)) return true; }
  if (have(m, mFoW) && m.life > 1) { int p = least_mine(m, s, blue_, mFoW); if (p >= 0) { lose(m, mFoW); lose(m, p); m.life--; m.storm++; yard(m, mFoW); SAY("      you Force it, exiling %s\n", NAME[p]); if (fight(s, m, mFoW, keep, depth + 1)) return true; } }
  return false; }
/* Your spell is on the stack. Does it resolve? will: how likely they are to use a Force on it. */
static bool fight_(S &s, Me &m, int spell, const Cost &keep, int depth, double will);
static bool fight(S &s, Me &m, int spell, const Cost &keep, int depth, double will) {
  if (imagine || (spell != mBauble && spell != mDD)) return fight_(s, m, spell, keep, depth, will);
  int to = spare(m, s); bool could = !nullrod(m, s) && ((in_hand(s, Daze) && island(s) >= 0 && to < 1) || (in_hand(s, Force_of_Will) && pitchable(s, Force_of_Will, U)) || (in_hand(s, Force_of_Negation) && pitchable(s, Force_of_Negation, U))), rod = m.bauble; bool ok = fight_(s, m, spell, keep, depth, will);
  bool still = !m.veiled && counter_for(s, m, spell, spare(m, s)).c >= 0;
  if (spell == mBauble) { au(A_BCAST); au(A_BFREE, could); au(ok ? A_BRES : A_BSTOP); au(A_BFREE_LET, ok && still); }
  else if (rod) { au(A_DDB); au(A_DDB_OK, ok); au(A_DDB_LET, ok && still); } else { au(A_DDC); au(A_DDC_LET, ok && still); }
  return ok; }
static bool fight_(S &s, Me &m, int spell, const Cost &keep, int depth, double will) {
  bool hard = will >= 1 || F01() < will;
  for (int go = 0; go < 8; go++) {
    if (P.kill && m.bauble == 1 && !m.veiled && !in_play(s, Vexing_Bauble) && (spell == mDD || spell == mUnearth || spell == mOracle || spell == mScour) && free_counter(s, creature_(spell)))
      for (auto &b : BUST) if (b.instant && in_hand(s, b.c) && ocolor(b.color, b.mana - 1, false)) { ocolor(b.color, b.mana - 1, true); they_lose(s, b.c); m.theycast |= b.color == U; au(A_BUST); SAY("      they use %s on Bauble\n", F[b.c].name); lose_bauble(s, m, b.bounce); break; }
    int to = spare(m, s); Ans a = counter_for(s, m, spell, to); if (a.c < 0) return true;
    if ((a.c == Force_of_Will || a.c == Force_of_Negation) && !hard) return true;
    they_cast(s, m, a);
    if (a.tax < 99 && to >= a.tax) { Cost t(a.tax, MP{0, 0}); pay_up(m, s, t, keep); continue; }
    bool big = spell == mDD || spell == mOracle || spell == mUnearth || spell == mScour || depth || m.dd, b = spell == mBauble && P.defend;
    if (!answer(s, m, keep, depth, big, big || b)) { if (!imagine && spell == mDD) { STOP_[a.c]++; if (have(m, mVeil)) { au(A_VIH); au(A_VIH_G, !affordable(m, s, cost_of(m, mVeil))); } } return false; }
    if (m.veiled) return true; }
  return true; }

/* ------------------------------------------------------------------ after Doomsday */
static bool win_;                                            /* you've won */
static const u16 KILLS[] = {Fatal_Push, Swords_to_Plowshares, Lightning_Bolt, Galvanic_Blast, Snuff_Out, Galvanic_Discharge, Sheoldreds_Edict, Fragment_Reality, Abrade};
static int devotion(const Me &m) { return 2 + m.narco + m.frog + m.sent + 2 * (m.ridd + m.rperm); }
static bool oracle_trigger(S &s, Me &m) {                    /* Oracle is in play and its ability is on the stack */
  if (in_hand(s, Stifle) && omana(1, 0, false)) { they_lose(s, Stifle); omana(1, 0, true); m.theycast = true; SAY("      they Stifle the Oracle trigger\n"); if (nullrod(m, s) || !answer(s, m, {}, 0, false, true)) return false; }
  if (m.n > devotion(m) - 2) for (int k : KILLS) if (in_hand(s, k) && ocolor(F[k].pip[0], F[k].mv > 1 ? 1 : 0, false)) { ocolor(F[k].pip[0], F[k].mv > 1 ? 1 : 0, true); they_lose(s, k); m.theycast |= k == Fatal_Push; SAY("      they use %s on Oracle\n", F[k].name); if (!answer(s, m, {}, 0, k == Fatal_Push, true)) return false; }
  if (m.n > devotion(m) - 2 && in_hand(s, Kozileks_Command) && om.size() >= 4) { they_lose(s, Kozileks_Command); SAY("      they Kozilek's Command Oracle\n"); if (!answer(s, m, {}, 0, false, true)) return false; }
  if (m.n > devotion(m) - 2 && !nullrod(m, s) && in_hand(s, Solitude) && pitchable(s, Solitude, W)) { they_lose(s, Solitude); pitch(s, W); SAY("      they Solitude Oracle\n"); if (!answer(s, m, {}, 0, false, true)) return false; }
  if (m.n > devotion(m) - 2 && !nullrod(m, s) && in_hand(s, Pyrokinesis) && pitchable(s, Pyrokinesis, R)) { they_lose(s, Pyrokinesis); pitch(s, R); SAY("      they Pyrokinesis Oracle\n"); if (!answer(s, m, {}, 0, false, true)) return false; }
  return m.n <= devotion(m); }
/* One thing you can do after Doomsday */
struct Act { u8 kind, a, b; };                               /* 0 cast (a), 1 crack Bauble, 2 Mox (imprint a), 3 land (a), 4 Veil to draw */
struct Seq { Act a[10]; int n; };
static int bow;                                              /* their Bowmasters in play: each hits you when you draw */
static void act_draw(Me &m, int k = 1) { k = riddle(m, k); while (k-- > 0) { if (!m.n) return; m.hand[m.nh++] = m.lib[--m.n]; m.life -= bow; } }
/* If nothing gets countered, is there a win this turn? Fills in the plays. */
static int nodes;
/* Positions already ruled out in this search, so playing the same cards in another order isn't looked at twice */
static struct { uint64_t h; uint32_t call; int depth; } RULED[4096]; static uint32_t call_ = 0;
static uint64_t mix(uint64_t x) { x *= 0x9E3779B97F4A7C15ull; x ^= x >> 29; x *= 0xBF58476D1CE4E5B9ull; return x ^ x >> 32; }
static uint64_t hash_(const Me &m) {      /* the order of your hand and lands doesn't matter; the order of your library does */
  static uint64_t Z[4][256]; if (!Z[0][0]) for (int a = 0; a < 4; a++) for (int b = 0; b < 256; b++) Z[a][b] = mix(a * 256 + b + 1); uint64_t h = 0;
  for (int i = 0; i < m.nh; i++) h += Z[0][m.hand[i]]; for (int i = 0; i < m.nl; i++) h += Z[1][m.land[i] * 2 + m.ltap[i]] + (m.land[i] == mSaga ? Z[2][200 + m.lore[i]] : 0); for (int i = 0; i < m.nm; i++) h += Z[2][m.mox[i] * 2 + m.mtap[i]]; for (int i = 0; i < m.nd; i++) h += Z[3][m.dsick[i] * 2 + m.dtap[i]]; for (int i = 0; i < m.nf; i++) h += Z[3][m.fl[i] + 8];
  uint64_t k = m.n; for (int i = m.n; i-- && i >= m.n - 6;) k = k * 67 + m.lib[i]; h = mix(h ^ k); k = m.gy[mOracle] * 16 + m.gy[mBauble]; k = k * 64 + m.life + 32; k = k * 8 + m.bauble; k = k * 4 + m.btap; k = k * 4 + m.recast; k = k * 2 + m.landed; k = k * 2 + m.veiled; k = k * 2 + m.theycast; k = k * 8 + m.narco; k = k * 8 + m.ridd; k = k * 8 + m.cp; k = k * 32 + (m.gyl & 31); k = k * 4 + (m.lurrus & 3); k = k * 2 + (m.owe > 0); return mix(h ^ k ^ mix(m.jace * 64 + m.jused * 32 + m.sent + 977)); }
static bool win_from(const Me &m, const S &s, Seq &q, int depth);
static bool win_now(const Me &m, const S &s, Seq &q, int depth) {
  if (!depth) call_++; uint64_t h = hash_(m); auto &e = RULED[h & 4095]; if (e.call == call_ && e.h == h && e.depth <= depth) return false;
  if (win_from(m, s, q, depth)) return true; if (nodes <= 4000) e = {h, call_, depth}; return false; }
static void spend(Me &m, int c) { if (c == mLurrus) m.lurrus = 3; else lose(m, c); }     /* imprint it: Lurrus waits outside the hand's own list */
/* 2: only count a win that still works if they kill Oracle in response, with few enough cards left that its devotion isn't needed */
static int SAFE_ = 0;
static bool win_from(const Me &m, const S &s, Seq &q, int depth) {
  if (++nodes > 4000 || depth > 8 || m.life <= 0) return false; bow = in_play(s, Orcish_Bowmasters);
  auto go = [&](Me &t, Act a) { q.a[q.n++] = a; if (win_now(t, s, q, depth + 1)) return true; q.n--; return false; };
  bool rod = nullrod(m, s);
  if (m.frog && have(m, mOracle) && have(m, mUnearth) && !m.gy[mOracle]) { Me t = m; lose(t, mOracle); yard(t, mOracle); if (go(t, {7, 0, 0})) return true; }      /* discard Oracle to Frog, then Unearth it */
  if (m.n <= devotion(m) - SAFE_ && have(m, mOracle) && affordable(m, s, cost_of(m, mOracle))) { q.a[q.n++] = {0, mOracle, 0}; return true; }
  if (m.n <= devotion(m) - SAFE_ && have(m, mUnearth) && m.gy[mOracle] && affordable(m, s, cost_of(m, mUnearth))) { q.a[q.n++] = {0, mUnearth, 0}; return true; }
  if (m.jace && !m.jused && m.n) {                           /* the Jace token: -3 to draw, -1 to surveil. No mana, and no spell for them to counter */
    if (m.jace >= 3) { Me t = m; t.jace -= 3; t.jused = 1; act_draw(t); if (go(t, {8, 0, 0})) return true; }
    Me t = m; t.jace--; t.jused = 1; mill(t); if (go(t, {9, 0, 0})) return true; }
  int sp = spare(m, s); if (!m.landed) for (int c : {mCavern, mGrave, mRiver, mSlick, mTomb, mPool, mSwamp, mIsle, mSaga}) if (have(m, c)) { if (m.cathar && c != mSwamp && c != mIsle) continue; if (c == mSlick && m.nl > 2) continue; Me t = m; lose(t, c); t.land[t.nl] = c; t.lore[t.nl] = c == mSaga && !m.sea && !m.moon; t.ltap[t.nl++] = 0; if (P.shock && (c == mGrave || c == mPool || c == mTomb) && !m.sea && !m.moon) t.owe = t.nl; t.landed = true; if (go(t, {3, (u8)c, 0})) return true; }
  if (!rod && have(m, mMox) && m.nh > 1) for (int c = 0; c < mPool; c++) if (have(m, c) && COL[c] && c != mOracle) { bool dup = false; for (int d = 0; d < c; d++) if (have(m, d) && COL[d] == COL[c] && value(m, s, d, true) <= value(m, s, c, true) && d != mOracle && d != mScour && d != mUnearth) dup = true; if (dup) continue; Me t = m; lose(t, mMox); lose(t, c); t.mox[t.nm] = COL[c]; t.mtap[t.nm++] = 0; if (go(t, {2, (u8)c, 0})) return true; }
  if (!rod && have(m, mMox) && m.lurrus == 1) { Me t = m; lose(t, mMox); t.lurrus = 3; t.mox[t.nm] = B; t.mtap[t.nm++] = 0; if (go(t, {2, mLurrus, 0})) return true; }
  if (!sp) return false;
  if (have(m, mRitual)) { Me t = m; if (pay_up(t, const_cast<S &>(s), cost_of(m, mRitual), {}, true)) { lose(t, mRitual); for (int i = 0; i < 3; i++) t.fl[t.nf++] = B; if (go(t, {0, mRitual, 0})) return true; } }
  if (m.n >= 2 && have(m, mScour)) { Me t = m; if (pay_up(t, const_cast<S &>(s), cost_of(m, mScour), {}, true)) { lose(t, mScour); for (int i = 0; i < 2; i++) mill(t); act_draw(t); if (go(t, {0, mScour, 0})) return true; } }
  if (m.n >= 1 && have(m, mConsider)) for (int k = 0; k < 2; k++) { if (k && m.n < 2) break; Me t = m; if (!pay_up(t, const_cast<S &>(s), cost_of(m, mConsider), {}, true)) break; lose(t, mConsider); if (k) mill(t); act_draw(t); if (go(t, {0, mConsider, (u8)k})) return true; }
  if (m.n >= 1 && have(m, mRiddler)) { Me t = m; if (pay_up(t, const_cast<S &>(s), cost_of(m, mRiddler), {}, true)) { lose(t, mRiddler); t.ridd++; act_draw(t); if (go(t, {0, mRiddler, 0})) return true; } }
  if (m.n >= 1 && m.bauble && !m.btap) { Me t = m; if (pay_up(t, const_cast<S &>(s), {{0, 0}}, {}, true)) { t.bauble--; if (t.bauble) t.btap = 0; t.gy[mBauble]++; act_draw(t); if (go(t, {1, 0, 0})) return true; } }
  if (m.n >= 1 && have(m, mVeil) && m.theycast) { Me t = m; if (pay_up(t, const_cast<S &>(s), cost_of(m, mVeil), {}, true)) { lose(t, mVeil); act_draw(t); if (go(t, {4, 0, 0})) return true; } }
  if (m.n >= 1 && m.lurrus == 2 && !m.recast && m.gy[mBauble] && !m.bauble) { Me t = m; if (pay_up(t, const_cast<S &>(s), {{0, 0}}, {}, true)) { t.recast = 1; t.gy[mBauble]--; t.bauble = 1; t.btap = 0; if (go(t, {5, 0, 0})) return true; } }
  if (have(m, mBauble)) { Me t = m; if (sp >= 4 && pay_up(t, const_cast<S &>(s), {{0, 0}}, {}, true)) { lose(t, mBauble); t.bauble++; if (go(t, {0, mBauble, 0})) return true; } }
  if (m.n >= 1 && have(m, mPonder)) for (int k = 0; k < std::min(3, m.n); k++) { Me t = m; if (!pay_up(t, const_cast<S &>(s), cost_of(m, mPonder), {}, true)) break; lose(t, mPonder); std::swap(t.lib[t.n - 1], t.lib[t.n - 1 - k]); act_draw(t); if (go(t, {0, mPonder, (u8)k})) return true; }
  if (m.n >= 3 && have(m, mBS)) { Me t = m; if (pay_up(t, const_cast<S &>(s), cost_of(m, mBS), {}, true)) { lose(t, mBS); act_draw(t, 3);
      for (int a = 0; a < NMY; a++) if (have(t, a)) for (int b = 0; b < NMY; b++) if (have(t, b) > (a == b)) { if (a != mOracle && b != mOracle && !t.gy[mOracle] && !have(t, mOracle)) continue; Me v = t; lose(v, a); lose(v, b); v.lib[v.n++] = b; v.lib[v.n++] = a; if (go(v, {0, mBS, (u8)(a << 0)})) { q.a[depth].kind = 6; q.a[depth].a = a; q.a[depth].b = b; return true; } } } }
  return false; }

/* The pile, top card first. S Scour, N Consider, C Cavern, O Oracle, E Unearth, M Mox, F Force, V Veil, L Watery Grave, K Bauble */
static const char *PILES[] = {"SCOEO", "NOECO", "SOFEO", "NOEFO", "OCEOF", "OFEOC", "SEOMO", "SEOCO", "OECOF", "SOVEO", "OCOLF", "NAOCO", "SOAEO", "AOCOF", "NOAEO", "SAOEO", "SOMEO", "BSOME", "QOCOF", "QOFOC", "BSMOE", "EOMSF", "COMOE", "OSLOE", "SBLOE", "EONMS", "MMOLE", "FNCOF", "SONEL"};   /* BSOME (Liam): Brainstorm for Scour, Oracle and Mox, put Oracle back and mill it, Unearth with nothing left in the library. Killing Oracle doesn't save them */
static int pile_card(char c) { switch (c) { case 'S': return mScour; case 'N': return mConsider; case 'C': return mCavern; case 'O': return mOracle; case 'E': return mUnearth; case 'M': return mMox; case 'F': return mFoW; case 'V': return mVeil; case 'L': return mGrave; case 'A': return mNarco; case 'B': return mBS; case 'Q': return mRiddler; } return mBauble; }
static bool build(const Me &m, const char *p, Me &t) {
  u8 av[NMY]; memcpy(av, m.gy, NMY); for (int i = 0; i < m.n; i++) av[m.lib[i]]++; u8 l[5];
  for (int i = 0; i < 5; i++) { int c = pile_card(p[i]); if (c == mNarco && !P.npile) return false; if (av[c] <= 0) { if (c == mScour || c == mConsider || c == mMox || (c == mUnearth && !have(m, mUnearth)) || c == mNarco || c == mBS || c == mRiddler || (c == mOracle && i < 4 && !av[mOracle] && !have(m, mOracle))) return false; bool ok = false; for (int d : {mGrave, mDaze, mFoW, mSlick, mDelta, mSwamp, mBS, mRitual}) if (av[d] > 0) { c = d; ok = true; break; } if (!ok) return false; } av[c]--; l[4 - i] = c; }
  t = m; memcpy(t.lib, l, 5); t.n = 5; memset(t.gy, 0, sizeof t.gy); t.gyl = 0; t.top = 5; return true; }

static bool their_turn(S &s, Me &m); static int top_power(const S &s, int k, int cap = 99);
static void untap_me(Me &m, S &s) {
  m.turn++; memset(m.ltap, 0, sizeof m.ltap); memset(m.mtap, 0, sizeof m.mtap); memset(m.dtap, 0, sizeof m.dtap); memset(m.dsick, 0, sizeof m.dsick); m.nf = m.cp = 0; m.lazy = 0; m.btap = 0; m.fsick = m.fatk = 0; m.lsick = m.rsick = m.latk = m.ratk = 0; m.landed = m.veiled = m.theycast = false; m.owe = 0; m.recast = 0; m.storm = 0; m.ssick = m.satk = m.jused = 0; m.jev = m.jace > 0; (void)s; }
/* Jace's Saga (Alchemy: Reality Fracture), an enchantment land. I: it gains "T: add U". II: it gains "U, T: conjure Jace's Sentinel onto the battlefield". III: empower Jace 3.
 * It gets a lore counter as it enters and after each of your draws, and is sacrificed once chapter III is done, so you have it for three of your turns. You can answer chapter III by using it
 * one last time: for U, which lasts the main phase, or for a second Sentinel. Under Blood Moon or Harbinger it gets no more counters and isn't sacrificed, and keeps abilities it already gained.
 * Empower Jace 3: three loyalty on your Jace token, made first if you have none. He has -1: surveil 1, and -3: draw a card. The Sentinel is a 1/3 that gets +1/+0 and can't be blocked while you have a Jace planeswalker. */
static bool can_sent(const Me &m, const S &s, int i) { if (m.land[i] != mSaga || m.lore[i] < 2 || m.ltap[i]) return false; Me t = m; t.ltap[i] = 1; return affordable(t, s, {{U, 0}}); }
static int saga_up(const Me &m, const S &s) { for (int i = 0; i < m.nl; i++) if (can_sent(m, s, i)) return i; return -1; }
static void make_sent(Me &m, S &s, int i, bool plan = false) { m.ltap[i] = 1; pay_up(m, s, {{U, 0}}, {}, plan); m.sent++; m.ssick++; if (!plan) SAY("    Jace's Saga conjures a Sentinel\n"); }
/* After your draw: each Saga's next chapter */
static void saga_step(Me &m, S &s, bool plan = false) {
  if (m.sea || m.moon) return;
  for (int i = m.nl; i--;) if (m.land[i] == mSaga && ++m.lore[i] >= 3) {
    int n = 0; for (int k = 0; k < m.nh; k++) { int c = m.hand[k]; if (!land_(c)) n += c == mDT || c == mFrog ? 2 : c == mDRS || c == mPonder || c == mBS || c == mConsider || c == mMyst || c == mTS || c == mPush; }
    bool body = P.sgs && !m.dd && !plan && !have(m, mDD) && can_sent(m, s, i) && spare(m, s) - 2 + !m.landed >= std::min(n, 2 + (P.sgs > 1 ? -2 : 0));
    if (body) make_sent(m, s, i); else if (!m.ltap[i]) { if (m.nf < 30) m.fl[m.nf++] = U; }
    bool stop = false; if (!plan) for (int c : {Stifle, Consign_to_Memory}) if (!stop && in_hand(s, c) && omana(1, 0, false) && rnd(100) < (m.dd ? 100 : 50)) { omana(1, 0, true); they_lose(s, c); m.theycast = true; stop = true; SAY("      they %s the last chapter\n", F[c].name); }
    if (!stop) { m.jace += 3; m.jev = 1; } if (!plan) SAY("    Jace's Saga finishes%s\n", stop ? "" : ": Jace, with three more loyalty"); lift(m, i); yard(m, mSaga); } }
static void carpet_mana(Me &m, const S &s, int k) { m.cp += k * isles(s); }     /* each Carpet's mana is all one color, picked when you use it */
static void paint(Me &m, int col) { for (; m.cp > 0; m.cp--) if (m.nf < 9) m.fl[m.nf++] = col; }
/* Psychic Frog: cards you'd happily discard to make it bigger, and cards in your graveyard you don't need for a pile */
static int junk(const Me &m, const S &s, double top) { int k = 0; if (m.dd) return 0; for (int i = 0; i < m.nh; i++) k += value(m, s, m.hand[i], true) < top; return k; }
static void feed(Me &m, const S &s, int k) { while (k-- > 0 && m.nh) { int c = least_mine(m, s); lose(m, c); yard(m, c); m.fcnt++; SAY("      discard %s to Frog\n", NAME[c]); } }
static bool spare_gy(int c) { return land_(c) || c == mPonder || c == mBS || c == mRitual || c == mDaze || c == mFoW || c == mMyst || c == mDT || c == mTS || c == mIoK || c == mDuress || c == mPush || c == mPierce || c == mCruise || c == mCarpet; }
static bool frog_flies(Me &m) { int k = 0; for (int c = 0; c < NMY; c++) if (spare_gy(c) && c != mCavern) k += m.gy[c]; if (k < 3 || have(m, mCruise) || have(m, mDig)) return false; k = 3; for (int c = NMY; c-- && k;) while (k && spare_gy(c) && c != mCavern && m.gy[c]) { m.gy[c]--; if (land_(c)) m.gyl--; k--; } return true; }
/* Attacks, and Deathrite's abilities with the mana you didn't use (really at the end of their turn, so it can still block).
 * Lurrus attacks for three with lifelink if nothing untapped would beat it and there's nothing big to hold off. True if that kills them. */
static void settle(Me &m) { int i = m.owe - 1; m.owe = 0; if (i < 0 || i >= m.nl || m.ltap[i]) return; if (m.life > 4 && (have(m, mVeil) || have(m, mPierce))) { m.life -= 2; SAY("      (2 life for %s, to keep mana up)\n", NAME[m.land[i]]); } else { m.ltap[i] = 1; SAY("      (%s came in tapped)\n", NAME[m.land[i]]); } }      /* a shock land you didn't use came in tapped, unless you want its mana on their turn */
static bool combat(S &s, Me &m) {
  settle(m);
  if (!P.fight_) return false;
  if (P.fight_ & 1) for (int i = 0; i < m.nd; i++) if (!m.dtap[i] && !m.dsick[i]) { bool keepup = deck == 1 && !m.dd; if (keepup) break;
    m.dtap[i] = 1; int j = -1; for (int k = 0; k < s.ngy; k++) if (is(s.gy[k], INSTANT | SORCERY)) j = k; int mine = -1; if (j < 0) for (int c = 0; c < NMY; c++) if (m.gy[c] && instsorc(c)) mine = c;
    if ((j >= 0 || (mine >= 0 && !have(m, mCruise) && !have(m, mDig))) && affordable(m, s, {{B, 0}})) { pay_up(m, s, {{B, 0}}); if (j >= 0) unbury(s, j); else m.gy[mine]--; s.life -= 2; SAY("    Deathrite drains 2 (they're at %d)\n", s.life); continue; }
    j = -1; for (int k = 0; k < s.ngy; k++) if (is(s.gy[k], CREATURE)) j = k; if (j >= 0 && m.life < 14 && affordable(m, s, {{G, 0}})) { pay_up(m, s, {{G, 0}}); unbury(s, j); m.life += 2; SAY("    Deathrite gains 2\n"); continue; }
    m.dtap[i] = 0; }
  int up = 0, bodies = 0; for (int i = 0; i < s.np; i++) if ((s.p[i].c >= T_Spawn || is(s.p[i].c, CREATURE)) && !s.p[i].tap) { bodies++; up = std::max(up, power(s, i)); }
  if ((P.fight_ & 2) && m.lurrus == 2 && !m.lsick && up < 2 && top_power(s, 0) < 4) { m.latk = 1; m.life += 3; if (!bodies) s.life -= 3; SAY("    Lurrus attacks (you're at %d, they're at %d)\n", m.life, s.life); }
  if (m.frog > m.fsick && !m.dd) { int n = m.frog - m.fsick, dmg = n + m.fcnt; bool safe_ = top_power(s, 0) + top_power(s, 1) < m.life - 4, kill = dmg + m.nh >= s.life; if ((safe_ || kill) && (!bodies || frog_flies(m))) { if (kill && dmg < s.life) feed(m, s, s.life - dmg), dmg = s.life; m.fatk = 1; s.life -= dmg; SAY("    Frog attacks for %d (they're at %d)\n", dmg, s.life); if (s.life > 0) drawk(m, s, 1); } }
  if (m.sent > m.ssick) { int n = m.sent - m.ssick, pw = 1 + (m.jev || m.jace), dmg = n * pw; bool free_ = m.jev || m.jace; int in = top_power(s, 0) + top_power(s, 1); if ((free_ || !bodies) && (dmg >= s.life || in < m.life - 6 || !top_power(s, 0))) { m.satk = n; s.life -= dmg; SAY("    Jace's Sentinel attacks for %d%s (they're at %d)\n", dmg, free_ ? ", unblockable" : "", s.life); } }
  if (!(m.dd && (have(m, mVeil) || have(m, mPierce)))) for (int i; (i = saga_up(m, s)) >= 0;) make_sent(m, s, i);      /* really at the end of their turn, or in response to something */
  if (m.rperm && !m.rsick && (top_power(s, 0) < 4 || s.life <= 4)) { m.ratk = 1; s.life -= 4 * m.rperm; SAY("    Riddler attacks (they're at %d)\n", s.life); }
  return s.life <= 0; }
/* If you pass now, and nothing gets countered, do you win next turn? 2: even if they Strip Mine your best land. */
static int next_turn(const Me &m, const S &s) {
  if (m.n < 1) return 0; Me t = m; memset(t.ltap, 0, sizeof t.ltap); memset(t.mtap, 0, sizeof t.mtap); memset(t.dtap, 0, sizeof t.dtap); memset(t.dsick, 0, sizeof t.dsick); t.nf = 0; t.landed = t.veiled = t.theycast = false; t.owe = 0; t.recast = 0; t.btap = 0; t.ridd = 0; t.storm = 0; t.jused = 0; t.ssick = 0;
  for (int i = 0; i < t.carpet * isles(s) && t.nf < 6; i++) t.fl[t.nf++] = U; bow = 0; act_draw(t); saga_step(t, const_cast<S &>(s), true); Seq q; q.n = 0; nodes = 0; if (!win_now(t, s, q, 0)) return 0; if (!t.nl) return 2;
  int b = 0; for (int i = 1; i < t.nl; i++) if (bits(lmask(t.land[i])) > bits(lmask(t.land[b]))) b = i; t.nl--; t.land[b] = t.land[t.nl]; t.lore[b] = t.lore[t.nl]; t.ltap[b] = t.ltap[t.nl]; q.n = 0; nodes = 0; return win_now(t, s, q, 0) ? 2 : 1; }
/* No win this turn. Play a land, or start the win now if that makes next turn's better. */
static bool prepare(const Me &m, const S &s, Act &a) {
  if (!m.landed) for (int c : {mGrave, mSlick, mRiver, mTomb, mSewers, mPool, mSwamp, mIsle, mCavern, mSaga}) if (have(m, c)) { a = {3, (u8)c, 0}; return true; }
  if (m.n < 2 || !count_sources(m, s)) return false; int best = next_turn(m, s); bool found = false; if (best == 2) return false;
  auto look = [&](const Me &t, Act x) { int v = next_turn(t, s); if (v > best) { best = v; a = x; found = true; } };
  if (have(m, mScour)) { Me t = m; if (pay_up(t, const_cast<S &>(s), cost_of(m, mScour), {}, true)) { lose(t, mScour); for (int i = 0; i < 2; i++) mill(t); act_draw(t); look(t, {0, mScour, 0}); } }
  if (have(m, mConsider)) for (int k = 0; k < 2; k++) { Me t = m; if (pay_up(t, const_cast<S &>(s), cost_of(m, mConsider), {}, true)) { lose(t, mConsider); if (k) mill(t); act_draw(t); look(t, {0, mConsider, (u8)k}); } }
  if (have(m, mPonder)) for (int k = 0; k < std::min(3, m.n); k++) { Me t = m; if (pay_up(t, const_cast<S &>(s), cost_of(m, mPonder), {}, true)) { lose(t, mPonder); std::swap(t.lib[t.n - 1], t.lib[t.n - 1 - k]); act_draw(t); look(t, {0, mPonder, (u8)k}); } }
  if (have(m, mRiddler)) { Me t = m; if (pay_up(t, const_cast<S &>(s), cost_of(m, mRiddler), {}, true)) { lose(t, mRiddler); t.ridd++; act_draw(t); look(t, {0, mRiddler, 0}); } }
  if (m.bauble && !m.btap) { Me t = m; if (pay_up(t, const_cast<S &>(s), {{0, 0}}, {}, true)) { t.bauble--; act_draw(t); look(t, {1, 0, 0}); } }
  return found; }
/* Play out your turn after Doomsday. True if the game is over (win_ says who won). */
static bool dd_turn(S &s, Me &m) {
  if (m.cp) { int col = in_play(s, Harbinger_of_the_Seas) ? B : have(m, mVeil) ? G : U; for (int c : {U, B, G}) { Me x = m; paint(x, c); Seq q; q.n = 0; nodes = 0; if (win_now(x, s, q, 0)) { col = c; if (c != U || !have(m, mVeil)) break; } } paint(m, col); }
  for (int go = 0; go < 14; go++) {
    Seq q; q.n = 0; nodes = 0; Act a; int planned = -1;
    bool ok = false; if (P.safe) { SAFE_ = 2; ok = win_now(m, s, q, 0); SAFE_ = 0; if (!ok) q.n = 0, nodes = 0; }
    if (ok || win_now(m, s, q, 0)) a = q.a[0];
    else if (prepare(m, s, a)) bow = in_play(s, Orcish_Bowmasters), planned = a.kind == 0 && a.a == mConsider ? a.b : -1;
    else return false;
    switch (a.kind) {
      case 1: pay_up(m, s, {{0, 0}}); m.bauble--; m.gy[mBauble]++; ST.crack++; SAY("    crack Vexing Bauble\n"); drawk(m, s, 1); break;
      case 2: lose(m, mMox); spend(m, a.a); m.storm++; m.mox[m.nm] = COL[a.a]; m.mtap[m.nm++] = 0; SAY("    Chrome Mox, exiling %s\n", NAME[a.a]); break;
      case 3: { bool tap = a.a == mSewers || (a.a == mSlick && m.nl > 2) || (m.cathar && a.a != mSwamp && a.a != mIsle); lose(m, a.a); m.land[m.nl] = a.a; m.lore[m.nl] = a.a == mSaga && !m.sea && !m.moon; m.ltap[m.nl++] = tap; if (a.a == mGrave || a.a == mPool || a.a == mTomb) { if (P.shock) { if (!tap && !m.sea && !m.moon) m.owe = m.nl; } else if (m.life > 3) m.life -= 2; else m.ltap[m.nl - 1] = 1; } } m.landed = true; SAY("    play %s\n", NAME[a.a]); break;
      case 4: pay_up(m, s, cost_of(m, mVeil)); lose(m, mVeil); m.storm++; SAY("    Veil of Summer, to draw\n"); if (fight(s, m, mVeil, {})) { m.veiled = true; draw1(m, s); } break;
      case 7: lose(m, mOracle); yard(m, mOracle); SAY("    discard Oracle to Frog\n"); break;
      case 8: m.jace -= 3; m.jused = 1; SAY("    Jace: draw a card\n"); drawk(m, s, 1); break;
      case 9: m.jace--; m.jused = 1; SAY("    Jace: surveil %s away\n", m.n ? NAME[m.lib[m.n - 1]] : "nothing"); mill(m); break;
      case 5: pay_up(m, s, {{0, 0}}); m.recast = 1; m.gy[mBauble]--; SAY("    Lurrus: Vexing Bauble\n"); if (fight(s, m, mBauble, {})) m.bauble = 1; else m.gy[mBauble]++; break;
      default: { int c = a.kind == 6 ? mBS : a.a; bool cav = c == mOracle && false; Cost keep; if (have(m, mVeil)) keep.push_back({G, 0});
        if (c == mOracle) for (int i = 0; i < m.nl; i++) if (m.land[i] == mCavern && !m.ltap[i] && !in_play(s, Harbinger_of_the_Seas)) { Me t = m; S u = s; t.ltap[i] = 1; if (pay_up(t, u, {{U, 1}})) { m = t; s = u; cav = true; break; } }
        if (!cav) pay_up(m, s, cost_of(m, c), keep); lose(m, c); m.storm++; SAY("    cast %s%s\n", NAME[c], cav ? " with Cavern" : "");
        if (c == mRitual) { yard(m, c); for (int i = 0; i < 3; i++) m.fl[m.nf++] = B; break; }
        if (c == mUnearth) { bool shut = false; for (int i = 0; i < s.np; i++) if (s.p[i].c == Deathrite_Shaman && !s.p[i].tap && !s.p[i].sick) { bool g = ocolor(G, 0, false); if (g) { ocolor(G, 0, true); s.p[i].tap = 1; shut = true; SAY("      their Deathrite exiles Oracle\n"); break; } }
          if (!shut && in_play(s, Soul_Guide_Lantern)) { shut = true; SAY("      Soul-Guide Lantern exiles your graveyard\n"); m.gy[mOracle] = 1; }
          if (!shut && in_hand(s, Surgical_Extraction) && !nullrod(m, s)) { they_lose(s, Surgical_Extraction); SAY("      Surgical Extraction on Oracle\n"); m.theycast = true; if (!answer(s, m, {}, 0, false, true)) { shut = true; Me t = m; m.n = 0; for (int i = 0; i < t.n; i++) if (t.lib[i] != mOracle) m.lib[m.n++] = t.lib[i]; while (have(m, mOracle)) lose(m, mOracle); m.gy[mOracle] = 1; } }
          if (shut) { m.gy[mOracle]--; yard(m, mUnearth); break; } }
        double will = c == mScour ? P.pf : 1; if (!cav && !fight(s, m, c, keep, 0, will)) { yard(m, c); SAY("      countered\n"); break; }
        if (c == mOracle) { if (oracle_trigger(s, m)) { win_ = true; return true; } break; }
        if (c == mUnearth) { if (!m.gy[mOracle]) { yard(m, c); break; } m.gy[mOracle]--; yard(m, c); if (oracle_trigger(s, m)) { win_ = true; return true; } break; }
        if (c == mBauble) { m.bauble++; break; }
        if (c == mRiddler) { m.ridd++; drawk(m, s, 1); break; }
        yard(m, c);
        if (c == mScour) { for (int i = 0; i < 2 && m.n; i++) mill(m); drawk(m, s, 1); }
        else if (c == mConsider) { int k = 0; for (int j = 1; j >= 0; j--) { Me x = m; if (j && x.n) mill(x); bow = in_play(s, Orcish_Bowmasters); act_draw(x); Seq z; z.n = 0; nodes = 0; if (win_now(x, s, z, 0)) k = j; } if (planned >= 0) k = planned; if (k && m.n) mill(m); drawk(m, s, 1); }   /* Veil can have drawn a card since: look again */
        else if (c == mPonder) { if (m.n) std::swap(m.lib[m.n - 1], m.lib[m.n - 1 - std::min<int>(a.b, m.n - 1)]); drawk(m, s, 1); }
        else if (c == mBS) { drawk(m, s, std::min(3, m.n)); if (have(m, a.a) && have(m, a.b) > (a.a == a.b)) { lose(m, a.a); lose(m, a.b); m.lib[m.n++] = a.b; m.lib[m.n++] = a.a; } }
      } }
    if (m.life <= 0 || deckout) return true; }
  return false; }
static bool finish(S &s, Me &m, int turns); static void sleep_(); static void wake();
static void sampled(S &s, bool early_);
/* Doomsday resolved. Choose the pile: a win this turn if there is one, else the one that wins most often. */
static bool resolve(S &s, Me &m, bool deep) {
  m.life -= (m.life + 1) / 2; m.dd = true; yard(m, mDD); s.dd = 1; int best = -1; double bv = -1; Me t; SAY("    Doomsday resolves. %d life\n", m.life);
  static const int NP = sizeof PILES / sizeof *PILES; struct Try { int i, w, k; double b; } c[NP]; int nc = 0;
  for (int i = 0; i < NP; i++) { if (!build(m, PILES[i], t)) continue; Seq q; q.n = 0; nodes = 0; bool now = win_now(t, s, q, 0); double v = now ? 2 - 0.01 * i : i < 4 ? 1 - 0.01 * i : 0.1; if (now && !deep) { best = i; break; }
    c[nc++] = {i, 0, 0, v}; if (v > bv) { bv = v; best = i; } }
  if (deep && nc > 1) {      /* play them out from here: ten games each, then only the leaders go on, so the close calls get the most games */
    bool was = talk; talk = false; sleep_(); auto om0 = om; int kn = nknown; u16 k0[24]; memcpy(k0, KNOWN, sizeof k0); int cu = ctr_used; auto st = ST;
    auto better = [](const Try &a, const Try &b) { double x = (double)a.w / a.k + 1e-3 * a.b, y = (double)b.w / b.k + 1e-3 * b.b; return x > y; };
    static const struct { int upto, keep; } ROUND[] = {{10, 7}, {24, 4}, {48, 2}, {80, 1}};
    for (auto &r : ROUND) { for (int j = 0; j < nc; j++) { build(m, PILES[c[j].i], t); for (; c[j].k < r.upto; c[j].k++) { S u = s; Me x = t; sampled(u, false); win_ = deckout = false; c[j].w += finish(u, x, 6) && win_; om = om0; nknown = kn; memcpy(KNOWN, k0, sizeof k0); } }
      std::sort(c, c + nc, better); nc = std::min(nc, r.keep); }
    best = c[0].i; talk = was; wake(); ctr_used = cu; ST = st; win_ = deckout = false; }
  if (best < 0) { SAY("    no pile\n"); return false; }
  build(m, PILES[best], t); m = t; if (talk) { printf("    pile:"); for (int i = 4; i >= 0; i--) printf(" %s%s", NAME[m.lib[i]], i ? "," : "\n"); }
  return true; }
/* From after Doomsday to the end. True when it's over: win_ says if you won */
static bool finish(S &s, Me &m, int turns) {
  for (int go = 0; go < turns; go++) {
    if (dd_turn(s, m)) return true;
    if (combat(s, m)) { win_ = true; return true; }
    if (!their_turn(s, m)) return true;
    untap_me(m, s); if (!m.n) { deckout = true; return true; } draw1(m, s, false); saga_step(m, s); if (m.carpet) carpet_mana(m, s, m.carpet); }
  return true; }

/* ------------------------------------------------------------------ their turn. False if you're dead */
/* Damage your Deathrites and Narcomoebas can soak up by blocking their biggest attackers once. Deathrite can't block the big flyers. */
static int top_power(const S &s, int k, int cap) { int a = 0, b = 0; for (int i = 0; i < s.np; i++) { if (s.p[i].sick || !(s.p[i].c >= T_Spawn || is(s.p[i].c, CREATURE))) continue; int w = std::max(0, power(s, i)); if (w > cap) continue; if (w > a) b = a, a = w; else if (w > b) b = w; } return k ? b : a; }
/* the biggest attacker Lurrus could block: nothing that flies */
static int top_ground(const S &s) { int a = 0; for (int i = 0; i < s.np; i++) { int c = s.p[i].c; if (s.p[i].sick || !(c >= T_Spawn || is(c, CREATURE)) || c == Psychic_Frog || (c < T_Spawn && (F[c].flags & FLY))) continue; int w = power(s, i); if (w <= 6) a = std::max(a, w); } return a; }
/* every attacker that doesn't fly, biggest first */
static int grounds(const S &s, int *g) { int n = 0; for (int i = 0; i < s.np && n < 16; i++) { int c = s.p[i].c; if (s.p[i].sick || !(c >= T_Spawn || is(c, CREATURE)) || c == Psychic_Frog || (c < T_Spawn && (F[c].flags & FLY))) continue; g[n++] = power(s, i); } std::sort(g, g + n, [](int a, int b) { return a > b; }); return n; }
static int wall_(const S &s, const Me &m) { return m.rperm && !m.ratk ? top_power(s, 0, 6) : 0; }
static int chump_(const S &s, const Me &m0, int used = 0) { if (!P.chump) return 0; Me m = m0; if (!P.nblock) m.narco = 0; m.nd += std::max(0, m.sent - m.satk - used);      /* Sentinels too, if they haven't blocked already */
  if (m.narco && m.nd) return top_power(s, 0) + top_power(s, 1, 6); if (m.narco > 1) return top_power(s, 0) + top_power(s, 1); if (m.narco) return top_power(s, 0); return m.nd > 1 ? top_power(s, 0, 6) + top_power(s, 1, 6) : m.nd ? top_power(s, 0, 6) : 0; }
/* Daze on a spell of theirs that you could live with, when they can't pay. It costs you a land drop if you have another land to play, so not if that puts off Doomsday,
 * and against decks with counterspells the last Daze stays in hand for Doomsday unless a Force is there to do that. */
static Me *YOU = nullptr; static u16 DAZED[4]; static int ndz = 0, dzi = 0;
static bool daze_it(S &s, const Opt &o) {
  Me &m = *YOU; int c = o.c; for (int i = dzi; i < ndz; i++) if (DAZED[i] == c) { std::swap(DAZED[i], DAZED[dzi++]); return true; }      /* the turn is being played again, after a Force: it's still countered */
  if (m.dd || ndz > 3 || is(c, LAND) || F[c].mv < 1 || nullrod(m, s) || in_play(s, Hexing_Squelcher)) return false;
  bool dis = c == Thoughtseize || c == Inquisition_of_Kozilek || c == Duress || c == Juggernaut_Peddler, tut = have(m, mDT) || have(m, mMyst), dd = have(m, mDD) > 0; double x = dis ? (dd || tut ? 6 : 4) : V[c];
  bool blue = COPIES[Force_of_Will] + COPIES[Daze] + COPIES[Force_of_Negation] > 0; auto done = [&](const char *how) { SAY("    you %s their %s\n", how, F[c].name); DAZED[ndz++] = c; std::swap(DAZED[ndz - 1], DAZED[dzi++]); return true; };
  auto daze = [&]() { if (x < P.dthr || s.nm || !have(m, mDaze) || my_island(m) < 0) return false; if (P.dspare && blue && have(m, mDaze) < 2 && !(have(m, mFoW) && least_mine(m, s, blue_, mFoW) >= 0)) return false;
    int l = 0; for (int i = 0; i < m.nh; i++) l += land_(m.hand[i]) != 0; int next = m.nl + (l > 0) + m.nm + m.nd + 2 * have(m, mRitual), need = dd ? 3 : have(m, mDT) ? 5 : 4; if (l && (dd || tut) && next >= need && next - 1 < need) return false;
    int i = my_island(m); lose(m, mDaze); yard(m, mDaze); m.hand[m.nh++] = m.land[i]; lift(m, i); return true; };
  if (daze()) return done("Daze");
  /* Force too, against decks with no counterspells to save it for, if you have a card to spare */
  if (x >= P.fthr && !blue && have(m, mFoW)) { int p = least_mine(m, s, blue_, mFoW); if (p >= 0 && value(m, s, p, true) < P.fpit) { lose(m, mFoW); lose(m, p); yard(m, mFoW); m.life--; return done("Force"); } }
  return false; }
static bool their_turn(S &s, Me &m) {
  static const u16 FREE0[] = {Chrome_Mox, Mox_Opal, Mox_Jasper, Mishras_Bauble, Urzas_Bauble, Ornithopter, Tormods_Crypt, Engineered_Explosives, Surgical_Extraction};
  static const u16 UP[] = {Stifle, Stern_Scolding, Spell_Pierce, Flusterstorm};
  m.rex += m.ridd; m.rexnow = m.rex; m.ridd = 0;             /* warped Riddlers go to exile, and can be cast from there on a later turn */
  u16 spent[8]; int nsp = 0; auto tapland = [&](int k) { while (k-- > 0 && s.nl && nsp < 8) { int w = 0; for (int i = 1; i < s.nl; i++) if (bits(F[ID(s.land[i])].mask) < bits(F[ID(s.land[w])].mask)) w = i; spent[nsp++] = s.land[w]; s.land[w] = s.land[--s.nl]; } };   /* the mana they spend on the plays below */
  /* removal goes on Frog, Lurrus, then your Deathrite. Discarding saves Frog from damage */
  for (int k : {Swords_to_Plowshares, Fatal_Push, Sheoldreds_Edict, Bloodchiefs_Thirst, Galvanic_Discharge, Lightning_Bolt, Galvanic_Blast}) if (m.frog && in_hand(s, k) && s.nl >= (k == Sheoldreds_Edict ? 2 : 1) && rnd(100) < 85) { int d = k == Galvanic_Discharge || k == Lightning_Bolt ? 3 : k == Galvanic_Blast ? 2 : 99; they_lose(s, k); tapland(k == Sheoldreds_Edict ? 2 : 1); SAY("    they %s Frog\n", F[k].name);
    if (d < 9 && d - 1 - m.fcnt <= junk(m, s, 3.5)) { feed(m, s, d - 1 - m.fcnt); break; } if (k == Sheoldreds_Edict && m.sent) { m.sent--; yard(m, mSent); break; } m.frog--; m.fcnt = 0; if (k == Swords_to_Plowshares) m.life++; else yard(m, mFrog); break; }
  for (int k : {Swords_to_Plowshares, Lightning_Bolt, Galvanic_Discharge, Galvanic_Blast, Sheoldreds_Edict, Fatal_Push}) if (P.fight_ && m.lurrus == 2 && in_hand(s, k) && s.nl >= (k == Sheoldreds_Edict ? 2 : 1) && rnd(100) < (k == Fatal_Push ? 50 : 85)) { they_lose(s, k); m.lurrus = 3; SAY("    they %s Lurrus\n", F[k].name); if (k == Swords_to_Plowshares) m.life += 3; else yard(m, mLurrus); tapland(k == Sheoldreds_Edict ? 2 : 1); break; }
  for (int k : {Fatal_Push, Swords_to_Plowshares, Lightning_Bolt, Bloodchiefs_Thirst}) if (m.nd && in_hand(s, k) && (s.nl || k != Bloodchiefs_Thirst) && s.nl && rnd(100) < 75) { they_lose(s, k); m.nd--; if (k != Swords_to_Plowshares) yard(m, mDRS); else m.life++; SAY("    they %s your Deathrite\n", F[k].name); tapland(1); break; }
  for (int k : {Lightning_Bolt, Galvanic_Discharge, Fatal_Push, Bloodchiefs_Thirst, Swords_to_Plowshares}) if (m.sent && !m.nd && !nsp && in_hand(s, k) && s.nl && rnd(100) < (m.jace || m.sent > 1 ? 50 : 25)) { they_lose(s, k); tapland(1); m.sent--; SAY("    they %s a Sentinel\n", F[k].name); if (k == Swords_to_Plowshares) m.life++; else yard(m, mSent); break; }
  u16 st[24]; int ns = 0; auto stash = [&](int c) { while (in_hand(s, c) && ns < 24) { take(s, c); st[ns++] = c; } };
  { bool act = false; MS o[80]; int k = sources(m, s, o); bool g = false; for (int i = 0; i < k; i++) g |= o[i].kind != 2 && (o[i].mask & G) && !o[i].res; for (int i = 0; i < m.nd; i++) act |= !m.dtap[i]; if (act && g) stash(Reanimate); }
  HOLD = 0; hold = 0; for (int c : UP) if (in_hand(s, c) && s.nl >= (c == Stifle ? 1 : 2)) { HOLD = c; hold = 1; break; }
  if (m.bauble && P.kill && (P.kill == 1 || free_counter(s, false))) for (auto &b : BUST) if (in_hand(s, b.c) && s.nl - 0 >= b.mana) { bool ok = !b.color; for (int i = 0; i < s.nl; i++) ok |= (F[ID(s.land[i])].mask & b.color) != 0; if (!ok) continue;
      they_lose(s, b.c); au(A_BKILL); SAY("    they use %s on Bauble\n", F[b.c].name); lose_bauble(s, m, b.bounce); tapland(b.mana); break; }
  u16 aside[3]; int na = 0; if (m.bauble) { int need = in_hand(s, Force_of_Negation) && s.nl >= 4 ? 3 : in_hand(s, Daze) && s.nl >= 3 ? 2 : 0; if (need && F01() < P.adapt) for (int i = s.nl; i-- && na < need;) if ((F[ID(s.land[i])].mask & U)) { aside[na++] = s.land[i]; s.land[i] = s.land[--s.nl]; } }
  if (m.bauble) for (int c : FREE0) stash(c);
  YOU = &m; ndz = dzi = 0; COUNTER = P.dthr < 50 ? daze_it : nullptr; struct Off { ~Off() { COUNTER = nullptr; } } off;
  early = m.nl > 0; bool play1 = s.turn == 0 && m.turn == 0; S was = s; uint64_t r0 = rs[0], r1 = rs[1]; int c0 = s.cum, d0 = s.disc, t0 = s.stripped, best = turn(s, !play1), blocked = 0, fblock = 0, sblock = 0; auto wall = [&]() { blocked = 0; int w = wall_(s, m); if (w) { best = std::max(c0, best - w); s.cum = std::max(c0, s.cum - w); }
    if ((P.fight_ & 2) && m.lurrus == 2 && !m.latk) { int x = top_ground(s); if (x > 1) { best = std::max(c0, best - x) - 3; s.cum = std::max(c0, s.cum - x) - 3; blocked = x; } else if (x) { best = std::max(c0, best - 1); s.cum = std::max(c0, s.cum - 1); } }
    fblock = 0; if (!blocked && m.frog && !m.fatk) { int x = top_ground(s); if (x > 0 && x < 2 + m.fcnt + junk(m, s, 3)) { fblock = x; best = std::max(c0, best - x); s.cum = std::max(c0, s.cum - x); } }
    sblock = 0; if (m.sent > m.satk) { int g[16], n = grounds(s, g); int taken = blocked ? blocked : fblock; for (int i = 0; i < n && sblock < m.sent - m.satk; i++) { if (taken && g[i] == taken) { taken = 0; continue; } if (g[i] > 0 && g[i] < 3) { sblock++; best = std::max(c0, best - g[i]); s.cum = std::max(c0, s.cum - g[i]); } } } }; wall();
  /* Force or Daze the card that would win them the game */
  for (int tries = 0; tries < 3; tries++) { bool lethal = best - c0 >= m.life - chump_(s, m, sblock), bmb = bomb(s) && !bomb(was), sea = P.sea && in_play(s, Harbinger_of_the_Seas) && !in_play(was, Harbinger_of_the_Seas) && in_hand(was, Harbinger_of_the_Seas); int hate = -1; for (int c : {Blood_Moon, Magus_of_the_Moon, Chalice_of_the_Void, Anointed_Peacekeeper}) if (P.sea && in_play(s, c) && !in_play(was, c) && in_hand(was, c)) hate = c; if ((!lethal && !bmb && !sea && hate < 0) || in_play(was, Hexing_Squelcher)) break; int key = -1; for (int c : {Reanimate, Show_and_Tell, Sneak_Attack, Underworld_Breach, Omniscience}) if (in_hand(was, c) && !in_hand(s, c)) { key = c; break; }
    if (key < 0) for (int c : {Reanimate, Show_and_Tell, Sneak_Attack, Underworld_Breach}) if (in_hand(was, c) && lethal) { key = c; break; }
    if (key < 0 && sea) key = Harbinger_of_the_Seas; if (key < 0 && hate >= 0) key = hate;
    if (key < 0 && lethal) { double v = 0; for (int i = 0; i < was.nh; i++) { int c = ID(was.hand[i]); bool burn = c == Lightning_Bolt || c == Galvanic_Blast || c == Reanimate || c == Natural_Order || c == Green_Suns_Zenith || c == Shatterskull_Smashing || c == Kozileks_Command || c == Brain_Freeze; if (!is(c, LAND) && (burn || !is(c, INSTANT | SORCERY)) && copies(was, c) > copies(s, c) && V[c] > v) { v = V[c]; key = c; } } }   /* the best spell they cast */
    bool rod = nullrod(m, was); int p = least_mine(m, s, blue_, mFoW); if (key < 0 || rod) break; if (!is(key, CREATURE) && have(m, mPierce) && left_n < 2 && affordable(m, s, cost_of(m, mPierce))) { pay_up(m, s, cost_of(m, mPierce)); lose(m, mPierce); yard(m, mPierce); SAY("    you Spell Pierce their %s\n", F[key].name); they_lose(was, key); s = was; rs[0] = r0; rs[1] = r1; dzi = 0; best = turn(s, !play1); continue; }
    bool fow = have(m, mFoW) && p >= 0, dz = have(m, mDaze) && my_island(m) >= 0 && (int)left_n < 1; if (!fow && !dz) break;
    if (dz) { int i = my_island(m); lose(m, mDaze); yard(m, mDaze); m.hand[m.nh++] = m.land[i]; lift(m, i); } else { lose(m, mFoW); lose(m, p); yard(m, mFoW); m.life--; }
    SAY("    you %s their %s\n", dz ? "Daze" : "Force", F[key].name);
    if (in_hand(was, Force_of_Will) && pitchable(was, Force_of_Will, U)) { they_lose(was, Force_of_Will); pitch(was, U); if (key == Reanimate || true) { SAY("    they Force back\n"); s = was; rs[0] = r0; rs[1] = r1; dzi = 0; best = turn(s, !play1); continue; } }
    they_lose(was, key); s = was; rs[0] = r0; rs[1] = r1; dzi = 0; best = turn(s, !play1); }
  hold = 0; early = 0; for (int i = 0; i < nsp; i++) s.land[s.nl++] = spent[i]; for (int i = 0; i < na; i++) { s.land[s.nl++] = aside[i]; if (left_n < 27) left_m[left_n++] = {(u8)F[ID(aside[i])].mask, K_LAND, 0}; } for (int i = 0; i < ns; i++) if (s.nh < 24) s.hand[s.nh++] = st[i];
  om.clear(); for (int i = 0; i < left_n; i++) if (left_m[i].kind != K_FLOAT) om.push_back(left_m[i]);
  if (talk) { printf("  their turn %d: ", s.turn); printf("%d damage, %d lands, %d up, %d cards; in play:", s.cum - c0, s.nl, (int)om.size(), s.nh); for (int i = 0; i < s.np; i++) printf(" %s", F[s.p[i].c].name); printf(" | hand:"); for (int i = 0; i < s.nh; i++) printf(" %s,", F[ID(s.hand[i])].name); printf("\n"); }
  if (fblock) { SAY("    Frog blocks\n"); if (fblock > 1) { feed(m, s, fblock - 1 - m.fcnt); int w = -1; for (int k = 0; k < s.np; k++) if (!s.p[k].sick && (s.p[k].c >= T_Spawn || is(s.p[k].c, CREATURE)) && power(s, k) == fblock) w = k; if (w >= 0 && 1 + m.fcnt >= fblock) gone(s, w); } }
  if (sblock) SAY("    %d Sentinel%s\n", sblock, sblock > 1 ? "s block" : " blocks");
  if (blocked) { SAY("    Lurrus blocks\n"); if (blocked >= 2) { m.lurrus = 3; yard(m, mLurrus); } if (blocked <= 3) { int w = -1; for (int k = 0; k < s.np; k++) if (!s.p[k].sick && (s.p[k].c >= T_Spawn || is(s.p[k].c, CREATURE)) && power(s, k) == blocked) w = k; if (w >= 0) gone(s, w); } }
  if (best - c0 >= m.life) { int ch = chump_(s, m, sblock); if (best - c0 - ch >= m.life || !ch) { SAY("  they kill you\n"); return false; }
    SAY("    you chump block to stay alive\n"); m.life -= best - c0 - ch; int k = 1 + (ch > top_power(s, 0)); while (k--) { if (m.narco) { m.narco--; yard(m, mNarco); } else if (m.sent > m.satk + sblock) { m.sent--; yard(m, mSent); } else if (m.nd) { m.nd--; yard(m, mDRS); } } }
  else { int hit = s.cum - c0; if (m.jace && hit > 0) {      /* they send just enough of their attack at Jace */
      int g[40], n = 0, got = 0; for (int i = 0; i < s.np && n < 40; i++) if (!s.p[i].sick && (s.p[i].c >= T_Spawn || is(s.p[i].c, CREATURE)) && power(s, i) > 0) g[n++] = power(s, i); std::sort(g, g + n); for (int i = 0; i < n && !got; i++) if (g[i] >= m.jace && g[i] <= hit) got = g[i]; for (int i = n; i-- && got < m.jace;) if (got + g[i] <= hit) got += g[i];
      if (got) { m.jace = std::max(0, m.jace - got); hit -= got; SAY("    they attack Jace (%d loyalty left)\n", m.jace); } } m.life -= hit; } if (m.life <= 0) return false;
  m.chal = in_play(s, Chalice_of_the_Void) > 0; m.moon = moon(s) > 0; m.sea = in_play(s, Harbinger_of_the_Seas) > 0; m.ptax = in_play(s, Anointed_Peacekeeper) > 0; m.cathar = in_play(s, Thalia_Heretic_Cathar) > 0;
  int disc = s.disc - d0; au(A_DISC, disc); if (m.bauble) au(A_DISC_BOUT, disc); if (disc && veil_ready(m, s)) { go_green(m, s); { au(A_DISC_VEIL, disc); USED |= !imagine && P_card == mVeil; } pay_up(m, s, cost_of(m, mVeil)); lose(m, mVeil); yard(m, mVeil); draw1(m, s); SAY("    Veil of Summer stops their discard\n"); disc = 0; }
  /* Brainstorm in response, to hide your two best cards on top of the library */
  if (P.bsd && disc > 0 && have(m, mBS) && m.n > 3 && !in_play(s, Orcish_Bowmasters) && affordable(m, s, {{U, 0}})) { double top_ = 0; for (int i = 0; i < m.nh; i++) if (!land_(m.hand[i])) top_ = std::max(top_, value(m, s, m.hand[i], true)); if (top_ >= 6) {
      pay_up(m, s, {{U, 0}}); lose(m, mBS); yard(m, mBS); drawk(m, s, 3); int put[2] = {-1, -1}; for (int g = 0; g < 2; g++) { int w = -1; double v = -1; for (int i = 0; i < m.nh; i++) if (!land_(m.hand[i])) { double x = value(m, s, m.hand[i], true); if (x > v) { v = x; w = m.hand[i]; } } if (w >= 0) { put[g] = w; lose(m, w); } } for (int g = 1; g >= 0; g--) if (put[g] >= 0) m.lib[m.n++] = put[g]; m.top = 2; SAY("    you Brainstorm in response, hiding %s and %s\n", put[0] >= 0 ? NAME[put[0]] : "-", put[1] >= 0 ? NAME[put[1]] : "-"); } }
  while (disc-- > 0 && (m.nh || m.lurrus == 1)) { int w = -1; double v = -1; for (int i = 0; i < m.nh; i++) { if (land_(m.hand[i])) continue; int hc = m.hand[i]; double x = value(m, s, hc, true); bool ddh = have(m, mDD) > 0; if (P.disc == 1) x += hc == mDD ? 20 : !ddh && (hc == mDT || hc == mMyst) ? 15 : 0; if (P.disc == 2) x += hc == mVeil || hc == mBauble || (hc == mFoW && !nullrod(m, s)) ? 20 : 0; if (x > v) { v = x; w = m.hand[i]; } } if (m.lurrus == 1 && v < 4.4) { m.lurrus = 3; yard(m, mLurrus); SAY("    they make you discard Lurrus\n"); continue; } if (w < 0) break; if (w >= 0) { au(A_DISC_TOOK); lose(m, w); yard(m, w); SAY("    they make you discard %s\n", NAME[w]); } }
  for (int k = s.stripped - t0; k > 0 && m.nl; k--) { int b = 0; auto sc = [&](int i) { return m.land[i] == mSaga ? P.jwaste : bits(lmask(m.land[i])) * 2 + greenland(m.land[i]); }; for (int i = 1; i < m.nl; i++) if (sc(i) > sc(b)) b = i; if (can_sent(m, s, b)) make_sent(m, s, b); SAY("    Strip Mine on %s\n", NAME[m.land[b]]); yard(m, m.land[b]); lift(m, b); }
  return true; }

/* ------------------------------------------------------------------ guessing their hand */
static void sampled(S &s, bool early_) {                     /* deal them another hand they could have */
  u16 pool[90]; int n = 0, h = s.nh; u16 kn[24]; int nk = 0, K[24]; int left = nknown; memcpy(K, KNOWN, 0); u16 K2[24]; memcpy(K2, KNOWN, sizeof K2);
  for (int i = 0; i < s.nh; i++) { bool f = false; for (int j = 0; j < left; j++) if (K2[j] == ID(s.hand[i])) { K2[j] = K2[--left]; kn[nk++] = s.hand[i]; f = true; break; } if (!f) pool[n++] = s.hand[i]; }
  for (int i = s.top; i < s.n; i++) pool[n++] = s.lib[i];
  for (int tries = 0; tries < 12; tries++) { for (int i = 0; i < h - nk; i++) std::swap(pool[i], pool[i + rnd(n - i)]);
    s.nh = 0; for (int i = 0; i < nk; i++) s.hand[s.nh++] = kn[i]; for (int i = 0; i < h - nk; i++) s.hand[s.nh++] = pool[i]; if (!early_ || nk || counters(s) || rnd(100) < 40) break; }
  int k = 0; for (int i = h - nk; i < n; i++) s.lib[s.top + k++] = pool[i]; s.n = s.top + k; shuffle(s); }
static bool fresh(const S &s) { return looks == 1 && ctr_used == 0 && s.turn <= 3; }   /* they kept a hand for a counterspell, and haven't used one */

/* ------------------------------------------------------------------ going for it */
struct Cfg { int land, to; int mox, carpet, bauble, ts, rit, order, col; };   /* land: what you play, to: what a fetch finds */
static void enter_mine(Me &m, S &s, int c, bool in_dd = false) {
  bool basic = c == mSwamp || c == mIsle, plain = P.shock && (m.sea || m.moon) && !basic, tap = (!plain && (c == mSewers || (c == mSlick && m.nl > 2))) || (m.cathar && !basic), shocks = !plain && (c == mGrave || c == mPool || c == mTomb);
  m.land[m.nl] = c; m.lore[m.nl] = c == mSaga && !m.sea && !m.moon; m.ltap[m.nl++] = tap; if (shocks && !P.shock) m.life -= 2; else if (shocks && !tap) m.owe = m.nl; (void)in_dd;      /* owe: you pay the 2 life if you use its mana this turn. If not, it came in tapped */
  if (c == mSewers && !plain && m.n) { int t = m.lib[m.n - 1]; if (!m.dd && value(m, s, t, false) < 3.3) mill(m); } }
static void land_drop(Me &m, S &s, int c, int to) {
  lose(m, c); m.landed = true; SAY("    play %s%s%s\n", NAME[c], to != c ? " for " : "", to != c ? NAME[to] : "");
  if (fetch_(c) && to != c) { m.life--; yard(m, c); if (fetch_out(m, to)) { mix(m); if (in_hand(s, Stifle) && omana(1, 0, false) && m.nl < 3) { they_lose(s, Stifle); omana(1, 0, true); m.theycast = true; SAY("      they Stifle the fetch\n"); if (nullrod(m, s) || !have(m, mDaze) || !om.empty() || my_island(m) < 0) { m.lib[m.n++] = to; mix(m); return; } int i = my_island(m); lose(m, mDaze); yard(m, mDaze); m.hand[m.nh++] = m.land[i]; lift(m, i); SAY("      you Daze it\n"); } enter_mine(m, s, to); if (!m.ltap[m.nl - 1]) { m.lazy = m.nl; m.lazyc = to; m.lazyf = c; } } }
  else enter_mine(m, s, c); }
static Cost keeping(const Me &m, const Cfg &c) {             /* mana you want left once Doomsday is cast */
  Cost a, b; for (int i = 0; i < std::min(1, have(m, mVeil)); i++) a.push_back(cost_of(m, mVeil)[0]); a.push_back({0, 0}); if (m.bauble) a.pop_back();
  b = {{U, 0}, {B, 0}}; if (!have(m, mScour)) b.push_back({U, 0}); return c.order ? b + a : a + b; }
/* Try to cast Doomsday this way. -1: you can't pay for it. 0: it didn't resolve. 1: it did */
static int attempt(S &s, Me &m, const Cfg &c, bool deep) {
  if (c.land >= 0) land_drop(m, s, c.land, c.to);
  if (c.mox) { if (nullrod(m, s)) return -1; int w = -1; double v = 99; for (int i = 0; i < m.nh; i++) { int x = m.hand[i]; if (land_(x) || !COL[x] || !(COL[x] & B || c.mox == 2)) continue; if (c.mox == 2 && !(COL[x] & U)) continue; if (x == mDD && have(m, mDD) < 2) continue; if (x == mRitual && have(m, mRitual) <= c.rit) continue; if (x == mDT && !have(m, mDD)) continue; double y = value(m, s, x, true); if (y < v) { v = y; w = x; } } if (w < 0) return -1;
    lose(m, mMox); spend(m, w); m.storm++; m.mox[m.nm] = COL[w]; m.mtap[m.nm++] = 0; SAY("    Chrome Mox, exiling %s\n", NAME[w]); }
  if (!c.carpet) paint(m, c.col);
  Cost dd = cost_of(m, mDD), keep = keeping(m, c);
  /* what's still to be paid, with each Ritual turning one black into three */
  auto rest = [&](int rit, bool need_dt) { Cost k; int b = 3 + (need_dt ? 1 : 0), g = need_dt ? 1 : 0; for (int i = 0; i < rit; i++) b -= 2; if (b < 0) { g = std::max(0, g + b); b = 0; } if (rit) b = std::max(b, 1); for (int i = 0; i < b; i++) k.push_back({B, 0}); for (int i = 0; i < g; i++) k.push_back({0, 0}); return k; };
  bool dt = !have(m, mDD); if (dt && !have(m, mDT)) return -1;
  if (c.carpet) { if (!pay_up(m, s, cost_of(m, mCarpet), rest(c.rit, dt))) return -1; lose(m, mCarpet); m.storm++; SAY("    Carpet of Flowers\n"); if (fight(s, m, mCarpet, rest(c.rit, dt), 0, P.fc)) { m.carpet++; if (isles(s)) SAY("    (%d %s mana from it in the second main phase)\n", isles(s), c.col == G ? "green" : c.col == U ? "blue" : "black"); carpet_mana(m, s, 1); paint(m, c.col); } else yard(m, mCarpet); }
  if (c.bauble) { if (!pay_up(m, s, cost_of(m, mBauble), rest(c.rit, dt))) return -1; lose(m, mBauble); m.storm++; ST.baub++; SAY("    Vexing Bauble\n"); if (fight(s, m, mBauble, rest(c.rit, dt), 0, P.force)) { m.bauble++; ST.baubres++; } else yard(m, mBauble); }
  if (c.ts && !have(m, mTS)) return -1;
  if (c.ts) { if (!pay_up(m, s, cost_of(m, mTS), rest(c.rit, dt))) return -1; lose(m, mTS); yard(m, mTS); m.storm++; m.life -= 2; SAY("    Thoughtseize\n"); if (fight(s, m, mTS, rest(c.rit, dt), 0, 0)) { int w = -1; for (int k : {Force_of_Will, Daze, Force_of_Negation, Flusterstorm, Spell_Pierce, Stifle}) if (in_hand(s, k)) { w = k; break; } if (w < 0) for (int i = 0; i < s.nh; i++) { int k = ID(s.hand[i]); if (!is(k, LAND) && (w < 0 || want(s, k, 1) > want(s, w, 1))) w = k; } if (w >= 0) { SAY("      takes %s\n", F[w].name); they_lose(s, w); } nknown = 0; for (int i = 0; i < s.nh; i++) KNOWN[nknown++] = ID(s.hand[i]); } }
  for (int i = 0; i < c.rit; i++) { if (!have(m, mRitual)) return -1; Cost r = rest(c.rit - i, dt); if (!affordable(m, s, r) || !pay_up(m, s, cost_of(m, mRitual), Cost(r.begin() + 1, r.end()) + keep)) return -1; lose(m, mRitual); yard(m, mRitual); m.storm++; for (int k = 0; k < 3; k++) m.fl[m.nf++] = B; SAY("    Dark Ritual\n"); }
  if (dt) { if (!affordable(m, s, cost_of(m, mDT) + dd) || !pay_up(m, s, cost_of(m, mDT), dd + keep)) return -1; lose(m, mDT); yard(m, mDT); m.storm++; SAY("    Demonic Tutor\n"); if (!left_in(m, mDD)) return 0; if (!fight(s, m, mDT, dd + keep, 0, P.fd)) return 0; fetch_out(m, mDD); mix(m); m.hand[m.nh++] = mDD; }
  if (!pay_up(m, s, dd, keep)) return -1;
  lose(m, mDD); m.storm++; SAY("    DOOMSDAY\n"); ST.tries++; bool hv = have(m, mVeil) || have(m, mBauble) || m.bauble; ST.had += hv; int up = m.bauble ? 3 : !have(m, mVeil) ? 0 : affordable(m, s, cost_of(m, mVeil)) ? 2 : 1, own = std::min(2, (have(m, mFoW) && !m.bauble) + (have(m, mDaze) && !m.bauble)); bool ok_ = fight(s, m, mDD, keep); if (deep) { UP_[up][own][0]++; UP_[up][own][1] += ok_; } if (!ok_) { yard(m, mDD); ST.countered++; ST.stuck += hv; SAY("      countered\n"); return 0; }
  ST.resolved++; return resolve(s, m, deep) ? 1 : 0; }

static void sleep_() { if (!imagine++) std::swap(rs[0], dream[0]), std::swap(rs[1], dream[1]); }
static void wake() { if (!--imagine) std::swap(rs[0], dream[0]), std::swap(rs[1], dream[1]); }
struct Keep { std::vector<Src> o; int k, cu; u16 kn[24]; decltype(ST) st; bool t; uint64_t a, b; Keep() : o(om), k(nknown), cu(ctr_used), st(ST), t(talk) { memcpy(kn, KNOWN, sizeof kn); talk = false; sleep_(); } void back() { om = o; nknown = k; ctr_used = cu; ST = st; memcpy(KNOWN, kn, sizeof kn); win_ = deckout = false; } ~Keep() { back(); talk = t; wake(); } };
static int land_options(const Me &m, Cfg *o) {
  int n = 0; if (m.landed) return 0; for (int c = mPool; c < NMY; c++) if (have(m, c)) { if (!fetch_(c) || m.sea || m.moon) { o[n++] = {c, c}; continue; }      /* under Blood Moon or Harbinger a fetchland is just a Mountain or an Island */
      for (int t : {mGrave, mPool, mTomb, mSewers, mSwamp}) if (left_in(m, t) && finds(c, t) && n < 14) { bool dup = false; for (int i = 0; i < n; i++) dup |= fetch_(o[i].land) && o[i].to == t; if (!dup) o[n++] = {c, t}; } }
  return n; }
static double going_wins;                                    /* how often the last choice won */
/* The best way to go this turn, and how often it wins against hands they could have */
static double best_way(const S &s, const Me &m, Cfg &out) {
  if (!have(m, mDD) && !have(m, mDT)) return -1;
  { int k = spare(m, s) + 2 * have(m, mRitual) + (have(m, mMox) && !nullrod(m, s)) + !m.landed + (have(m, mCarpet) ? isles(s) : 0) + m.cp; if (k < (have(m, mDD) ? 3 : 5)) return -1; }
  Cfg lands_[16], all[240]; int nl = land_options(m, lands_), n = 0; if (!nl) { lands_[0] = {-1, -1}; nl = 1; }
  Keep K; bool f = fresh(s);
  for (int l = 0; l < nl; l++) for (int x = 0; x < (have(m, mMox) ? 3 : 1); x++) for (int c = 0; c <= (have(m, mCarpet) && isles(s) && !m.carpet); c++) for (int b = 0; b <= (have(m, mBauble) && !m.bauble); b++) for (int t = 0; t <= (have(m, mTS) > 0); t++) for (int r = 0; r <= std::min(2, have(m, mRitual)); r++) for (int col : {B, G, U}) {
    if (col != B && !c && !m.cp) continue; if (col == G && !have(m, mVeil)) continue; Cfg g = {lands_[l].land, lands_[l].to, x, c, b, t, r, 0, col}; if (n >= 230) break; S u = s; Me v = m; u.nh = 0; auto o = om; om.clear(); int a = attempt(u, v, g, false); om = o; K.back(); if (a < 1) continue; all[n++] = g; Cfg h = g; h.order = 1; if (n < 230) all[n++] = h; }   /* first: could you pay for it at all? */
  if (!n) return -1;
  std::vector<std::pair<double, int>> v; std::vector<int> w(n), tr(n); auto run = [&](int i, int k) { for (int j = 0; j < k; j++) { S u = s; Me x = m; sampled(u, f); mix(x); win_ = deckout = false; int a = attempt(u, x, all[i], false); if (a == 1) { finish(u, x, 6); w[i] += win_; } K.back(); tr[i]++; } };
  int first_ = n > 40 ? 6 : 10; for (int i = 0; i < n; i++) { run(i, first_); v.push_back({-(double)w[i] / tr[i], i}); }
  /* don't think longer than you need to: drop the ways that are clearly behind, and stop once it's clearly a go */
  std::sort(v.begin(), v.end()); if (v[0].first == 0) { run(v[0].second, 14); if (!w[v[0].second]) return 0; }
  int top = std::min(n, 6); while (top > 1 && v[top - 1].first > v[0].first + 0.45) top--; for (int i = 0; i < top; i++) run(v[i].second, 12);
  { std::vector<std::pair<double, int>> y; for (int i = 0; i < top; i++) { int q = v[i].second; y.push_back({-(double)w[q] / tr[q], q}); } std::sort(y.begin(), y.end()); while (top > 1 && y[top - 1].first > y[0].first + 0.25) top--; v = y; if (top > 1) for (int i = 0; i < top; i++) run(v[i].second, 14); }
  std::vector<std::pair<double, int>> z; for (int i = 0; i < top; i++) { int q = v[i].second; z.push_back({-(double)w[q] / tr[q], q}); } std::sort(z.begin(), z.end()); int b = z[0].second; out = all[b]; { double e = (double)w[b] / tr[b]; if (e > P.wait + 0.2 && top == 1) return e; } w[b] = tr[b] = 0; run(b, 40);
  return (double)w[b] / tr[b]; }
static double survive(const S &s, const Me &m) { Keep K; int a = 0, N = 16; bool f = fresh(s); for (int i = 0; i < N; i++) { S u = s; Me x = m; sampled(u, f); a += their_turn(u, x); K.back(); } return (a + 0.5) / (N + 0.5); }

/* ------------------------------------------------------------------ setting up */
static double land_score(const Me &m, const S &s, int c, int to) {
  int b = blacks(m), u = 0; for (int i = 0; i < m.nl; i++) u += (lmask(m.land[i]) & U) && m.land[i] != mCavern; int k = lmask(to); bool g = green(m, false), wantg = have(m, mVeil) || have(m, mCarpet); double v = 0;
  if (to == mCavern) v = -1.5; else { if (k & B) v += b == 0 ? 6 : b < 3 ? 3 : 0.5; if (k & U) v += u == 0 ? 5 : 1; if (k & G) v += !g && wantg && (b || u) && b + have(m, mRitual) >= P.gwhen ? P.gland : 0.5; }
  if (to == mSewers || (to == mSlick && m.nl > 2)) { bool one = false; for (int i = 0; i < m.nh; i++) one |= !land_(m.hand[i]) && m.hand[i] != mDaze && m.hand[i] != mFoW && m.hand[i] != mOracle && m.hand[i] != mDD && m.hand[i] != mUnearth; v += one ? -4 : 0.8; }
  if (to == mSaga) { int o = m.nl; for (int i = 0; i < m.nh; i++) o += land_(m.hand[i]) && m.hand[i] != mSaga; v += m.nl && b ? P.sgl : o >= 2 ? P.sgl - 2.5 : -4; }
  if (to == mGrave || to == mPool || to == mTomb) v -= 0.5; if (c == mSlick) v += m.nl < 3 ? 1.2 : 0; if (fetch_(c)) { v -= 0.2; if ((m.nd || have(m, mDRS)) && !m.gyl) v += 2.5; if (have(m, mBS) && m.nl) v -= 0.8; if (P.bsl) { if (have(m, mBS) && !m.nl) v -= 1.5; if (m.top && m.n) { double x = value(m, s, m.lib[m.n - 1], false); if (m.lib[m.n - 1] == mDD || x > 6) v -= 6; else if (x < 4.5) v += 5; } } }
  if (to == mSwamp && (deck == 7 || deck == 15)) v += P.swamp; if (m.sea) v = to == mSwamp ? 9 : fetch_(c) ? 0.9 : 1; else if (m.moon) v = to == mSwamp || to == mIsle ? 9 : 1; return v; }
static void ponder(Me &m, S &s) { int k = std::min(3, m.n); double b = -1; int w = 0; for (int i = 0; i < k; i++) { double v = value(m, s, m.lib[m.n - 1 - i], false); if (v > b) { b = v; w = i; } } if (b < 5) mix(m); else { std::swap(m.lib[m.n - 1], m.lib[m.n - 1 - w]); m.top = k; } drawk(m, s, 1); }
static void brainstorm(Me &m, S &s) { int n0 = m.nh; drawk(m, s, 3); if (talk) { printf("      draws"); for (int i = n0; i < m.nh; i++) printf(" %s,", NAME[m.hand[i]]); printf("\n"); } int k = 0; for (int i = 0; i < 2 && m.nh; i++) { int w = least_mine(m, s); lose(m, w); m.lib[m.n++] = w; k++; SAY("      puts back %s\n", NAME[w]); } m.top = k; }
static void look1(Me &m, S &s) { if (m.n && value(m, s, m.lib[m.n - 1], false) < 3.6) mill(m); }
/* One play to set up. False when there's nothing left worth doing. */
static void peek(S &s, Me &m, int c) {                       /* Thoughtseize, Inquisition, Duress: take the best thing it can */
  if (c == mTS) m.life -= 2; auto ok = [&](int q) { return in_hand(s, q) && !is(q, LAND) && (c != mIoK || F[q].mv <= 3) && (c != mDuress || !is(q, CREATURE)); };
  int w = -1; for (int q : {Force_of_Will, Daze, Force_of_Negation, Flusterstorm, Spell_Pierce, Chalice_of_the_Void, Blood_Moon, Magus_of_the_Moon, Stifle}) if (ok(q)) { w = q; break; }
  if (w < 0) for (int i = 0; i < s.nh; i++) { int q = ID(s.hand[i]); if (ok(q) && (w < 0 || want(s, q, 1) > want(s, w, 1))) w = q; }
  if (w >= 0) { SAY("      takes %s\n", F[w].name); they_lose(s, w); } nknown = 0; for (int i = 0; i < s.nh; i++) KNOWN[nknown++] = ID(s.hand[i]); }
static int push_target(const S &s) { int w = -1; double v = 0; for (int i = 0; i < s.np; i++) { int c = s.p[i].c; if (c < T_Spawn && !(is(c, CREATURE) && F[c].mv <= 2)) continue; double x = power(s, i) + (c < T_Spawn ? 0.5 * V[c] : 0); if (x > v) { v = x; w = i; } } return w; }
static bool setup(S &s, Me &m) {
  struct O { double v; int c, how; } b = {0, -1, 0}; bool rdy = have(m, mDD); if (m.cp) paint(m, in_play(s, Harbinger_of_the_Seas) ? B : have(m, mPonder) || have(m, mBS) || have(m, mConsider) || have(m, mMyst) || have(m, mCruise) ? U : B); bool vh = P.vhold && veil_ready(m, s); auto can = [&](int c) { if (int bw = in_play(s, Orcish_Bowmasters)) if (c == mPonder || c == mConsider || c == mBS || c == mScour || c == mCruise || c == mRiddler) { int k = bw * (c == mBS || c == mCruise ? 3 : 1); if (m.life - k < 5 || (k > 1 && rdy)) return false; }   /* Bowmasters make drawing cards hurt */
    if (!affordable(m, s, cost_of(m, c))) return false; if (!vh) return true; Me x = m; S u = s; pay_up(x, u, cost_of(m, c), {{G, 0}}); return veil_ready(x, u); };
  auto add = [&](double v, int c, int how = 0) { if (v > b.v) b = {v, c, how}; };
  bool brew = have(m, mBS) && !m.landed && m.nl && !m.sea && !m.moon && (have(m, mStrand) || have(m, mDelta) || have(m, mTarn) || have(m, mCata)) && can(mBS) && !(have(m, mVeil) && false);
  if (P.bsm && !rdy && !have(m, mDT) && have(m, mMyst) && m.top == 0 && left_in(m, mDD) && can(mMyst) && m.nl + (!m.landed) + m.nm > 0) { if (spare(m, s) < 2) brew = false; else if (brew) brew = false; }
  if (brew && m.turn > 1) add(20, mBS);
  if (!m.landed) { Cfg o[16]; int n = land_options(m, o); double v = -99; int w = -1; for (int i = 0; i < n; i++) { double x = land_score(m, s, o[i].land, o[i].to); if (x > v) { v = x; w = i; } } if (w >= 0 && b.c < 0) { land_drop(m, s, o[w].land, o[w].to); return true; } }
  if (have(m, mTS) && can(mTS)) add(9, mTS);
  if (have(m, mIoK) && can(mIoK)) add(8.9, mIoK); if (have(m, mDuress) && can(mDuress)) add(8.8, mDuress);
  if (have(m, mPush) && can(mPush) && push_target(s) >= 0) add(4.9, mPush);
  if (have(m, mLorien) && can(mLorien)) { int L = 0; for (int i = 0; i < m.nh; i++) L += land_(m.hand[i]); if (!L && (left_in(m, mGrave) || left_in(m, mSewers))) add(m.nl < 3 ? 5.4 : 2.2, mLorien); }
  if (have(m, mDig) && can(mDig)) add(6.1, mDig);
  if (have(m, mFrog) && can(mFrog) && !(rdy && spare(m, s) < 3 && m.turn > 2)) add(m.frog ? 3.3 : m.turn <= 4 ? 5.7 : 4.9, mFrog);
  /* Jace: draw now, unless Doomsday is in hand and could be cast next turn, when that draw opens the pile. With Sentinels out he can stay and make them unblockable instead (jp=2) */
  if (m.jace && !m.jused && m.n && !(in_play(s, Orcish_Bowmasters) && m.life < 6)) { int next = m.nl + m.nm + m.nd + 1 + 2 * have(m, mRitual); bool hold_ = P.jp && rdy && next >= 3, ride = P.jp == 2 && m.sent && m.life > 8;
    if (m.jace >= 3 && !hold_ && !(ride && m.jace == 3)) add(6.6, mSaga, 300); else if (!hold_ && (m.jace == 2 || m.jace > 3 || (ride && m.jace == 3)) && !m.top) add(6.3, mSaga, 301); }
  if (saga_up(m, s) >= 0 && !(rdy && spare(m, s) < 3)) add(P.sval, mSaga, 302);
  if (have(m, mRiddler) && can(mRiddler)) add(m.nh <= 2 ? 5.3 : 4.3, mRiddler);
  if (m.rex > 0 && m.rexnow && affordable(m, s, {{U, 1}, {U, 1}, {0, 1}, {0, 1}, {0, 1}})) add(5.9, mRiddler, 100);
  if (have(m, mDRS) && can(mDRS) && m.nd < 2) add(m.turn <= 4 ? 8 : 4.8, mDRS);
  if (have(m, mBauble) && !m.bauble && can(mBauble) && !(P.bhold == 1 || (P.bhold == 2 && have(m, mFoW) && least_mine(m, s, blue_, mFoW) >= 0))) { if (have(m, mMox) && !nullrod(m, s) && m.nl < 3) { int w = -1; double v = 99; for (int i = 0; i < m.nh; i++) { int x = m.hand[i]; if (!land_(x) && COL[x] & (B | G) && value(m, s, x, true) < v) { v = value(m, s, x, true); w = x; } } if (w >= 0 && v < 5) add(10, mMox, w); } add(P.bfirst ? 8.5 : 6.5, mBauble); }
  if (have(m, mCarpet) && !m.carpet && can(mCarpet) && (isles(s) || !s.turn)) add(7, mCarpet);
  if (!rdy && have(m, mDT) && can(mDT) && left_in(m, mDD)) add(6, mDT);
  if (!rdy && !have(m, mDT) && have(m, mMyst) && can(mMyst) && m.top == 0 && left_in(m, mDD)) add(5.6, mMyst);
  if (!rdy && !have(m, mDT) && have(m, mVamp) && can(mVamp) && m.top == 0 && left_in(m, mDD)) add(5.7, mVamp);
  int want_ = -1; if (rdy && (have(m, mMyst) || have(m, mDT) || have(m, mVamp))) { double v = 3.9; for (int q : {mVeil, mFoW, mRitual, mBauble, mDaze}) if (left_in(m, q) && (instsorc(q) || have(m, mDT) || have(m, mVamp)) && value(m, s, q, false) > v) { v = value(m, s, q, false); want_ = q; } }
  if (want_ >= 0 && have(m, mMyst) && instsorc(want_) && can(mMyst) && !m.top) add(3.2, mMyst); else if (want_ >= 0 && have(m, mVamp) && can(mVamp) && !m.top) add(3.15, mVamp); else if (want_ >= 0 && have(m, mDT) && can(mDT)) add(3.1, mDT);
  if (have(m, mPonder) && can(mPonder) && !(m.top && rdy)) add(m.top ? 6.5 : 5, mPonder); if (have(m, mConsider) && can(mConsider)) add(m.top ? 6.4 : 4.6, mConsider); if (have(m, mBS) && can(mBS) && (m.turn > 1 || !rdy) && !(rdy && m.turn < P.bsr)) {
    bool need = true; if (P.bsf && !m.top) { int l = m.nl, ft = 0; for (int i = 0; i < m.nh; i++) l += land_(m.hand[i]) != 0, ft += fetch_(m.hand[i]); need = l < 2 || (!rdy && !have(m, mDT) && !have(m, mMyst) && !have(m, mVamp) && !ft) || m.turn >= (P.bsf > 1 ? 6 : 4); }
    if (P.bsh && !m.top && m.landed) { int ft = 0; for (int i = 0; i < m.nh; i++) ft += fetch_(m.hand[i]) != 0; if (ft && m.turn < (P.bsh > 1 ? 9 : 4)) need = false; }
    if (need) add(m.top ? 6 : 4, mBS); } if (have(m, mScour) && can(mScour) && !rdy && !m.top) add(3, mScour);
  if (have(m, mCruise) && can(mCruise)) add(6.2, mCruise);
  if (m.lurrus == 2) { if (!m.recast) { if (m.gy[mBauble] && !m.bauble && affordable(m, s, {{0, 0}})) add(7.5, mBauble, 100); else if (m.gy[mFrog] && can(mFrog) && !m.frog) add(6.5, mFrog, 100); else if (m.gy[mDRS] && can(mDRS) && m.nd < 2) add(6, mDRS, 100); else if (m.gy[mSent] && can(mSent)) add(4.5, mSent, 100); } if (m.bauble && !m.btap && !m.recast && spare(m, s) >= 2 && (m.bauble > 1 || !rdy)) add(3.5, mBauble, 200); }
  if (m.lurrus == 1 && can(mLurrus)) add(5.5, mLurrus); if (m.lurrus == 0 && spare(m, s) >= 3 && (m.turn >= 3)) add(2.5, mLurrus, 100);
  if (m.bauble == 1 && have(m, mBauble) && spare(m, s) >= 2) add(2, mBauble); if (m.bauble > 1 && spare(m, s) >= 1) add(2.1, mBauble, 200);   /* the second one first, so the shield never drops */
  /* Chrome Mox early, when it lets you cast something good this turn that you couldn't otherwise */
  if (P.moxe && b.v < 5.5 && have(m, mMox) && !nullrod(m, s) && m.nl) {
    int w = -1; double best_ = 4.2; for (int i = 0; i < m.nh; i++) { int x = m.hand[i]; if (land_(x) || !COL[x] || x == mDD) continue; bool dup = false; for (int j = 0; j < i; j++) dup |= m.hand[j] == x; if (dup) continue;
      double v = value(m, s, x, true); if (v >= 4.3) continue; Me y = m; lose(y, mMox); lose(y, x); y.mox[y.nm] = COL[x]; y.mtap[y.nm++] = 0; double g = 0; for (int c2 : {mDRS, mDT, mPonder, mTS, mIoK, mVamp, mMyst, mBauble}) if (have(y, c2) && !affordable(m, s, cost_of(m, c2)) && affordable(y, s, cost_of(y, c2)) && !(rdy && (c2 == mMyst || c2 == mVamp || c2 == mDT))) g = std::max(g, value(m, s, c2, true));
      if (g - 0.3 * v > best_) { best_ = g - 0.3 * v; w = x; } }
    if (w >= 0) { b = {9, mMox, w}; } }
  if (b.c < 0) return false;
  int c = b.c; Cost keep; if (have(m, mVeil)) keep.push_back({G, 0}); keep.push_back({0, 0});
  if (b.how == 300) { m.jace -= 3; m.jused = 1; SAY("    Jace: draw a card\n"); drawk(m, s, 1); return true; }
  if (b.how == 301) { m.jace--; m.jused = 1; SAY("    Jace: surveil\n"); look1(m, s); return true; }
  if (b.how == 302) { make_sent(m, s, saga_up(m, s)); return true; }
  if (c == mMox) { lose(m, mMox); spend(m, b.how); m.storm++; m.mox[m.nm] = COL[b.how]; m.mtap[m.nm++] = 0; SAY("    Chrome Mox, exiling %s\n", NAME[b.how]); return true; }
  if (c == mLurrus && b.how == 100) { pay_up(m, s, {{0, 0}, {0, 0}, {0, 0}}); m.lurrus = 1; SAY("    pay 3 for Lurrus\n"); return true; }
  if (b.how == 200) { pay_up(m, s, {{0, 0}}); m.bauble--; yard(m, mBauble); ST.crack++; SAY("    crack Vexing Bauble\n"); draw1(m, s); return true; }
  if (c == mRiddler && b.how == 100) { pay_up(m, s, {{U, 1}, {U, 1}, {0, 1}, {0, 1}, {0, 1}}, keep); m.storm++; m.rex--; SAY("    Quantum Riddler from exile\n"); if (!fight(s, m, mRiddler, keep, 0, 0.7)) { yard(m, mRiddler); SAY("      countered\n"); return true; } m.rperm++; m.rsick = 1; drawk(m, s, 1); return true; }
  Cost k = cost_of(m, c); pay_up(m, s, k, keep); m.storm++; SAY("    %s%s\n", NAME[c], b.how == 100 ? " (from the graveyard with Lurrus)" : "");
  if (b.how == 100) { m.recast = 1; m.gy[c]--; } else if (c == mLurrus) m.lurrus = 3; else lose(m, c); if (b.how == 100 && c == mDRS && m.cathar) ;
  if (c == mCruise) { int e = 7; for (int i = 0; i < NMY && e; i++) { int q = (i + mPool) % NMY; if (land_(q)) continue; while (m.gy[q] && e && q != mOracle && q != mScour && q != mUnearth && q != mBauble) { m.gy[q]--; e--; } } for (int i = 0; i < NMY && e; i++) while (m.gy[i] && e) { m.gy[i]--; if (land_(i)) m.gyl--; e--; } }
  if (c == mBauble) ST.baub++;
  double will = c == mBauble ? P.force : c == mLurrus ? std::min(1.0, P.fd + 0.2) : c == mDT || c == mFrog ? P.fd : c == mCarpet ? P.fc : 0; bool dazed = c == mBauble || c == mLurrus || c == mDRS || c == mTS || c == mDT || c == mCarpet || c == mCruise || c == mIoK || c == mDuress || c == mDig || c == mRiddler || c == mFrog; if (dazed && will < 1 && c != mBauble && F01() >= std::max(P.dz, c == mCarpet ? P.fc : 0.0)) dazed = false;
  if (dazed && !fight(s, m, c, keep, 0, will)) { yard(m, c == mLurrus ? mLurrus : c); SAY("      countered\n"); return true; }
  switch (c) {
    case mFrog: m.frog++; m.fsick++; return true; case mSent: m.sent++; m.ssick++; return true; case mRiddler: m.ridd++; drawk(m, s, 1); return true; case mDRS: m.dsick[m.nd] = 1; m.dtap[m.nd++] = 0; return true; case mBauble: m.bauble++; ST.baubres++; return true; case mCarpet: m.carpet++; carpet_mana(m, s, 1); return true; case mLurrus: m.lurrus = 2; m.lsick = 1; ST.lurr++; return true; }
  if (c == mTS || c == mIoK || c == mDuress) peek(s, m, c);
  if (c == mPush) { int i = push_target(s); if (i >= 0) { SAY("      kills %s\n", s.p[i].c < T_Spawn ? F[s.p[i].c].name : "a token"); gone(s, i); } }
  if (c == mLorien) { m.storm--; for (int q : {mGrave, mSewers, mPool, mIsle}) if (fetch_out(m, q)) { m.hand[m.nh++] = q; SAY("      cycled for %s\n", NAME[q]); break; } mix(m); yard(m, c); return true; }
  if (c == mDig) { int e = 6; for (int i = 0; i < NMY && e; i++) { int q = (i + mPool) % NMY; while (m.gy[q] && e && q != mOracle && q != mScour && q != mUnearth) { m.gy[q]--; if (land_(q)) m.gyl--; e--; } } for (int g = 0; g < 2; g++) { int w = -1; double v = -1; for (int i = 0; i < std::min(7 - g, m.n); i++) { double x = value(m, s, m.lib[m.n - 1 - i], false); if (x > v) { v = x; w = m.n - 1 - i; } } if (w >= 0) { m.hand[m.nh++] = m.lib[w]; memmove(m.lib + w, m.lib + w + 1, m.n - w - 1); m.n--; } } }
  int tg = rdy && want_ >= 0 ? want_ : mDD; if (c == mMyst || c == mDT || c == mVamp) SAY("      finds %s\n", NAME[tg]);
  if (c == mDT) { fetch_out(m, tg); mix(m); m.hand[m.nh++] = tg; }
  if (c == mVamp) m.life -= 2;
  if (c == mMyst || c == mVamp) { fetch_out(m, tg); mix(m); m.lib[m.n++] = tg; m.top = 1; }
  if (c == mPonder) ponder(m, s); if (c == mBS) brainstorm(m, s); if (c == mConsider) { look1(m, s); drawk(m, s, 1); } if (c == mScour) { for (int i = 0; i < 2 && m.n; i++) mill(m); drawk(m, s, 1); } if (c == mCruise) drawk(m, s, 3);
  yard(m, c); return true; }

/* ------------------------------------------------------------------ the deck */
static int LIST[NMY]; static u8 LAY[60];
#include <set>
#include <string>
using str_ = std::string; static str_ DNAME;
static void make_list(const char *arm, bool play) {
  static const int MAIN[NMY] = {4, 2, 1, 4, 4, 0, 1, 4, 1, 4, 3, 4, 4, 1, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 4, 0, 4, 0, 1, 1, 4, 0, 1, 4, 0, 0}; memcpy(LIST, MAIN, sizeof LIST); char buf[200]; snprintf(buf, sizeof buf, "%s", arm); char *more = strchr(buf, '/'); if (more) *more++ = 0; arm = buf;
  /* Liam's plans. Reanimator and UBx: -3 Ponder, -1 Mox, -1 Brainstorm (play) or Daze (draw), +3 Veil, +2 Carpet. Blink: -3 Ponder, -2 Mox, -2 Mystical, -1 Daze, +3 Veil, +3 Thoughtseize, +2 Carpet.
   * The others are guesses: the same cuts, with 2 Thoughtseize for the Carpets against decks with few Islands. */
  static const std::set<str_> BAUBLE_ = {"Dimir Reanimator", "UBx Tempo", "Azorius Blink", "Izzet Tempo"}, NEITHER_ = {"Izzet Lurrus", "Sneak and Show", "Daze Shredder", "Izzet Affinity", "Misson Breach"};
  bool plain_ = false; if (P.sb && !strcmp(arm, "none")) { if (BAUBLE_.count(DNAME)) arm = "bauble"; else if (!NEITHER_.count(DNAME)) plain_ = true; }      /* games 2 and 3: Bauble where it's good, and the main deck where there's no plan yet */
  int v = 3, b = 0; bool suited = false, none = false; if (!strcmp(arm, "veil")) v = 3, b = 0; else if (!strcmp(arm, "bauble")) v = 0, b = 3; else if (!strcmp(arm, "bauble2")) v = 0, b = 3, suited = true; else if (!strcmp(arm, "veil2")) suited = true; else if (!strcmp(arm, "split21")) v = 2, b = 1; else if (!strcmp(arm, "split12")) v = 1, b = 2; else if (!strcmp(arm, "none")) v = b = 0, none = true; else { fprintf(stderr, "no arm %s\n", arm); exit(1); }
  LIST[mVeil] = v; LIST[mBauble] = b; auto cut = [&](int c, int k) { LIST[c] -= k; };
  if (deck == 7) { if (suited) cut(mPonder, 1), cut(mMox, 2), cut(mMyst, 2), cut(mDaze, 3); else cut(mPonder, none ? 0 : 3), cut(mMox, 2), cut(mMyst, 2), cut(mDaze, 1); LIST[mTS] = 3; LIST[mCarpet] = 2; }
  else { if (suited) cut(mMox, 2), cut(mDaze, 3); else cut(mPonder, none ? 0 : 3), cut(mMox, 1), cut(play ? mBS : mDaze, 1); if (deck == 2 || deck == 13 || deck == 18 || deck == 20) LIST[mTS] = 2; else LIST[mCarpet] = 2; }
  if (P.game1 || plain_) memcpy(LIST, MAIN, sizeof LIST);
  for (char *q = more; q && *q;) { char *e = q; while (isalpha((unsigned char)*e)) e++; int c = -1; for (int i = 0; i < NMY; i++) if ((int)strlen(CODE[i]) == e - q && !strncmp(CODE[i], q, e - q)) c = i; if (c < 0) { fprintf(stderr, "no card %s\n", q); exit(1); } LIST[c] += strtol(e, &q, 10); if (*q == '/') q++; }
  int n = 0; for (int i = 0; i < NMY; i++) { if (LIST[i] < 0) { fprintf(stderr, "bad list\n"); exit(1); } n += LIST[i]; } if (n != 60) { fprintf(stderr, "%d cards\n", n); exit(1); }
  int k = 0, need[NMY]; std::vector<int> open_; memcpy(need, LIST, sizeof need); for (int c = 0; c < NMY; c++) for (int i = 0; i < MAIN[c]; i++, k++) if (need[c] > 0) { LAY[k] = c; need[c]--; } else open_.push_back(k);
  size_t o = 0; for (int c = 0; c < NMY; c++) while (need[c]-- > 0) LAY[open_[o++]] = c; }
static bool keep_mine(const Me &m, int size) {
  int l = 0; for (int i = 0; i < m.nh; i++) l += (land_(m.hand[i]) && m.hand[i] != mCavern); if (l == 1 && have(m, mSaga)) l = 0; if (l == 1 && have(m, mLorien)) l = 2; int can = have(m, mPonder) + have(m, mBS) + have(m, mConsider), tut = have(m, mDT) + have(m, mMyst) + have(m, mVamp), dd = have(m, mDD), fast = have(m, mDRS) + have(m, mMox) + have(m, mRitual), prot = have(m, mFoW) + have(m, mVeil) + have(m, mBauble) + have(m, mDaze) + have(m, mTS) + have(m, mIoK) + have(m, mDuress) + have(m, mPierce);
  if (size <= 4) return true; if (!l || l > 5) return false; if (size == 5) return true; if (l == 1 && !(can || have(m, mDRS) || have(m, mMox))) return false; if (!(dd || tut || can)) return false; if (size == 6) return true; return (dd || tut) ? (prot || can || fast) : can + prot >= 2 && l <= 4; }
static void deal(Me &m, const S &s) {
  for (int size = 7;; size--) { memset(&m, 0, sizeof m); m.life = 20; for (int i = 0; i < 60; i++) m.lib[m.n++] = LAY[i]; mix(m); for (int i = 0; i < 7; i++) m.hand[m.nh++] = m.lib[--m.n]; if (keep_mine(m, size)) { while (m.nh > size) { int w = least_mine(m, s); lose(m, w); memmove(m.lib + 1, m.lib, m.n++); m.lib[0] = w; } return; } } }

struct Res { bool win, over; int turn, res, tries; };
static uint64_t gseed; static int gturn;
static void reseed(int who) { uint64_t x = gseed * 0x9E3779B97F4A7C15ull + (gturn++ * 2 + who) * 0xBF58476D1CE4E5B9ull; for (int i = 0; i < 2; i++) { x ^= x >> 30; x *= 0xBF58476D1CE4E5B9ull; x ^= x >> 27; x *= 0x94D049BB133111EBull; x ^= x >> 31; rs[i] = x | 1; x += 0x9E3779B97F4A7C15ull; } for (int i = 0; i < 8; i++) rnd64(); }
static Res game(bool you_first) {
  S s; Me m; first = !you_first; open_hand(s); deal(m, s); opened = have(m, P_card); if (!P.lurrus) m.lurrus = 3; nknown = 0; om.clear(); ctr_used = 0; win_ = deckout = false; auto st = ST; Res r = {false, false, 0, 0, 0}; early = 0;
  if (talk) { printf("you keep:"); for (int i = 0; i < m.nh; i++) printf(" %s,", NAME[m.hand[i]]); printf("\nthey keep:"); for (int i = 0; i < s.nh; i++) printf(" %s,", F[ID(s.hand[i])].name); printf("\n"); }
  auto done = [&](bool w) { r.win = w; r.over = true; r.turn = m.turn; r.res = ST.resolved > st.resolved; r.tries = ST.tries - st.tries; return r; };
  bool had = false, cast_ = false; long bc = AU[A_BCAST]; SAW = USED = false; HOW = '?'; auto done2 = [&](bool w) { SAW |= have(m, P_card) > 0 || (P_card == mBauble && AU[A_BCAST] > bc) || USED; if (P_card == mBauble) USED = AU[A_BCAST] > bc;
    HOW = w ? 'w' : ST.resolved > st.resolved ? 'c' : ST.tries > st.tries ? 'b' : 'a';   /* a: never cast Doomsday. b: it was countered. c: it resolved and you still lost */ had |= have(m, mBauble); cast_ = AU[A_BCAST] > bc || AU[A_BRES] > 0 && false; au(A_BSEEN, had || cast_); au(A_BUSED, cast_); return done(w); };
  if (!you_first) { reseed(2); if (!their_turn(s, m)) return done2(false); }
  for (int t = 0; t < 14; t++) {
    reseed(1); untap_me(m, s); if (t || !you_first) { if (!m.n) return done2(false); draw1(m, s, false); saga_step(m, s); } if (m.carpet) carpet_mana(m, s, m.carpet);
    if (talk) { printf("turn %d (%d life), hand:", m.turn, m.life); for (int i = 0; i < m.nh; i++) printf(" %s,", NAME[m.hand[i]]); printf(" | lands:"); for (int i = 0; i < m.nl; i++) printf(" %s", NAME[m.land[i]]); if (m.nd) printf(" | %d Deathrite", m.nd); if (m.nm) printf(" | %d Mox", m.nm); if (m.bauble) printf(" | Bauble"); if (m.carpet) printf(" | Carpet"); if (m.sent) printf(" | %d Sentinel", m.sent); if (m.jace) printf(" | Jace %d", m.jace); if (m.lurrus) printf(" | Lurrus%s", m.lurrus == 1 ? " in hand" : m.lurrus == 2 ? "" : " gone"); printf("\n"); }
    int nh0 = -1; double alive = -1;
    for (int go = 0; go < 16; go++) {
      had |= have(m, mBauble); SAW |= have(m, P_card) > 0; int sig = m.nh * 100 + (spare(m, s) + m.cp) * 10 + m.landed + m.jace * 100000 + have(m, mDD) * 5000; if (sig != nh0) { nh0 = sig; Cfg c; double w = best_way(s, m, c);
        if (w >= 0) { if (alive < 0) alive = survive(s, m); double hold_ = alive * (P.wait - P.late * std::max(0, m.turn - 2)); SAY("   (going now wins %.0f%%. they don't kill you next turn: %.0f%%)\n", 100 * w, 100 * alive);
          if (w >= hold_) { int a = attempt(s, m, c, true); if (m.life <= 0) return done2(false); if (a == 1) { finish(s, m, 8); return done2(win_); } continue; } } }
      if (!setup(s, m)) break; if (m.life <= 0 || deckout) return done2(false); }
    while (m.nh > 7) { int w = least_mine(m, s); lose(m, w); yard(m, w); }
    if (combat(s, m)) return done2(true);
    reseed(2); if (!their_turn(s, m)) return done2(false); }
  r.turn = m.turn; r.res = 0; return r; }

int main(int argc, char **argv) {
#ifdef _WIN32
  full_speed();
#endif

  if (argc < 5) { fprintf(stderr, "usage: duel DECK veil|bauble|bauble2|split21|split12|none GAMES SEED [wait=] [late=] [force=] [defend=] [bfirst=] [first=0|1] [watch]\n"); return 1; }
  deck = -1; for (int i = 0; i < NDECKS; i++) if (!strcmp(DECKS[i].name, argv[1])) deck = i; if (deck < 0) { fprintf(stderr, "no deck %s\n", argv[1]); return 1; }
  long N = atol(argv[3]); uint64_t seed = strtoull(argv[4], 0, 10); int only = -1;
  auto set_ = [&](const char *a_) { char *argv[1] = {const_cast<char *>(a_)}; int i = 0; char *e = strchr(argv[i], '='); double v = e ? atof(e + 1) : 0; if (!strncmp(argv[i], "wait=", 5)) P.wait = v; else if (!strncmp(argv[i], "late=", 5)) P.late = v; else if (!strncmp(argv[i], "force=", 6)) P.force = v; else if (!strncmp(argv[i], "adapt=", 6)) P.adapt = v; else if (!strncmp(argv[i], "dz=", 3)) P.dz = v; else if (!strncmp(argv[i], "fd=", 3)) P.fd = v; else if (!strncmp(argv[i], "pf=", 3)) P.pf = v; else if (!strncmp(argv[i], "fc=", 3)) P.fc = v; else if (!strncmp(argv[i], "bait=", 5)) P.bait = v; else if (!strncmp(argv[i], "kill=", 5)) P.kill = v; else if (!strncmp(argv[i], "hate=", 5)) P.hate = v; else if (!strncmp(argv[i], "disc=", 5)) P.disc = v; else if (!strncmp(argv[i], "vhold=", 6)) P.vhold = v; else if (!strncmp(argv[i], "bhold=", 6)) P.bhold = v; else if (!strncmp(argv[i], "chump=", 6)) P.chump = v; else if (!strncmp(argv[i], "moxe=", 5)) P.moxe = v; else if (!strncmp(argv[i], "dthr=", 5)) P.dthr = v; else if (!strncmp(argv[i], "jp=", 3)) P.jp = v; else if (!strncmp(argv[i], "sgs=", 4)) P.sgs = v; else if (!strncmp(argv[i], "sgl=", 4)) P.sgl = v; else if (!strncmp(argv[i], "sval=", 5)) P.sval = v; else if (!strncmp(argv[i], "jwaste=", 7)) P.jwaste = v; else if (!strncmp(argv[i], "shock=", 6)) P.shock = v; else if (!strncmp(argv[i], "bsr=", 4)) P.bsr = v; else if (!strncmp(argv[i], "bsf=", 4)) P.bsf = v; else if (!strncmp(argv[i], "bsd=", 4)) P.bsd = v; else if (!strncmp(argv[i], "bsl=", 4)) P.bsl = v; else if (!strncmp(argv[i], "bsm=", 4)) P.bsm = v; else if (!strncmp(argv[i], "bsh=", 4)) P.bsh = v; else if (!strncmp(argv[i], "sb=", 3)) P.sb = v; else if (!strncmp(argv[i], "safe=", 5)) P.safe = v; else if (!strncmp(argv[i], "fthr=", 5)) P.fthr = v; else if (!strncmp(argv[i], "fpit=", 5)) P.fpit = v; else if (!strncmp(argv[i], "dspare=", 7)) P.dspare = v; else if (!strncmp(argv[i], "combat=", 7)) P.fight_ = v; else if (!strncmp(argv[i], "nblock=", 7)) P.nblock = v; else if (!strncmp(argv[i], "npile=", 6)) P.npile = v; else if (!strncmp(argv[i], "npitch=", 7)) P.npitch = v; else if (!strncmp(argv[i], "sea=", 4)) P.sea = v; else if (!strncmp(argv[i], "swamp=", 6)) P.swamp = v; else if (!strncmp(argv[i], "game1=", 6)) P.game1 = v; else if (!strcmp(argv[i], "bits")) bits_ = true;
    else if (!strncmp(argv[i], "cblank=", 7)) P.cblank = v; else if (!strncmp(argv[i], "blank=", 6)) P.blank = v; else if (!strncmp(argv[i], "gland=", 6)) P.gland = v; else if (!strncmp(argv[i], "vval=", 5)) P.vval = v; else if (!strncmp(argv[i], "gwhen=", 6)) P.gwhen = v; else if (!strncmp(argv[i], "lurrus=", 7)) P.lurrus = v; else if (!strncmp(argv[i], "anyveil=", 8)) P.anyveil = v; else if (!strncmp(argv[i], "defend=", 7)) P.defend = v; else if (!strncmp(argv[i], "bfirst=", 7)) P.bfirst = v; else if (!strncmp(argv[i], "first=", 6)) only = v; else if (!strcmp(argv[i], "watch")) talk = true;  };
  /* what was learned before: playbook.txt, next to this file */
  { std::string f = __FILE__; f = f.substr(0, f.find_last_of('/') + 1) + "playbook.txt"; if (getenv("PLAYBOOK")) f = getenv("PLAYBOOK"); FILE *b = fopen(f.c_str(), "r"); char l[600]; bool any = false; while (b && fgets(l, sizeof l, b)) { if (l[0] == '#') continue; char *q = strstr(l, " |"); if (!q) continue; *q = 0; if (strcmp(l, "*") && strcmp(l, argv[1])) continue; any = true; for (char *w = strtok(q + 2, " \n"); w; w = strtok(nullptr, " \n")) set_(w); } if (b) fclose(b); if (!any) fprintf(stderr, "no playbook at %s\n", f.c_str()); }
  for (int i = 5; i < argc; i++) set_(argv[i]);
  NPITCH = P.npitch;
  rs[0] = 88172645463325252ull; rs[1] = 1; values(); mark_hurts(); post = !P.game1; pick_deck();
  static const struct { int deck, card, n; } MORE[] = {{6, Abrade, 1}, {6, Meltdown, 1}, {6, Treasure_Cruise, -2}, {15, Abrade, 3}, {15, Lightning_Bolt, -2}, {15, Treasure_Cruise, -1}, {13, Shattering_Spree, 2}, {13, Tormods_Crypt, -2}, {7, Prismatic_Ending, 2}, {7, Phelia_Exuberant_Shepherd, -2}, {2, Into_the_Flood_Maw, 2}, {2, Stock_Up, -2}, {20, Engineered_Explosives, 3}, {20, Harbinger_of_the_Seas, -3}};
  if (P.hate) for (auto &x : MORE) if (x.deck == deck) COPIES[x.card] += x.n; for (auto &t : TUNED) if (t.deck == deck) V[t.card] = t.v; digs = true;
  P_card = !strncmp(argv[2], "bauble", 6) ? mBauble : !strcmp(argv[2], "none") ? mPonder : mVeil; if (getenv("CARD")) P_card = atoi(getenv("CARD"));
  for (int yf = 0; yf < 2; yf++) { if (only >= 0 && only != yf) continue; DNAME = argv[1]; make_list(argv[2], yf); memset(&ST, 0, sizeof ST); memset(OPEN, 0, sizeof OPEN); memset(AU, 0, sizeof AU); memset(STOP_, 0, sizeof STOP_); std::string bt, us; long w = 0, un = 0, res = 0, tr = 0, tt = 0; long byt[16] = {0};
    for (long g = 0; g < N; g++) { gseed = seed * 1000003 + g + yf * 500009ull; gturn = 0; dream[0] = gseed ^ 0xA5A5F00Dull; dream[1] = gseed * 31 + 7; reseed(0); if (talk) printf("\n=== game %ld, you're on the %s\n", g + 1, yf ? "play" : "draw"); Res r = game(yf); w += r.win; if (bits_) { char c = HOW == '?' ? 'a' : HOW; bt += SAW ? c - 32 : c; us += USED ? '1' : '0'; } OPEN[opened][0]++; OPEN[opened][1] += r.win; un += !r.over; res += r.res; tr += r.tries; if (r.win) tt += r.turn, byt[std::min(15, r.turn)]++; if (talk) printf(r.win ? "YOU WIN\n" : r.over ? "YOU LOSE\n" : "UNFINISHED\n"); }
    printf("%s,%s,%s,%ld,%.4f,%.4f,%.4f,%.3f,%.2f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%ld,%ld,%ld,%ld\n", argv[1], argv[2], yf ? "play" : "draw", N, (double)w / N, (double)un / N, (double)res / N, (double)tr / N, w ? (double)tt / w : 0, (double)ST.baub / N, (double)ST.baubres / N, (double)ST.veil / N, (double)ST.crack / N, (double)ST.lurr / N, (double)ST.had / N, (double)ST.stuck / N, OPEN[1][0], OPEN[1][1], OPEN[0][0], OPEN[0][1]); if (bits_) printf("BITS,%s,%s,%s,%llu,%s,%s\n", argv[1], argv[2], yf ? "play" : "draw", (unsigned long long)seed, bt.c_str(), us.c_str()); if (getenv("AUD")) for (int a = 0; a < NA; a++) printf("AUD,%s,%s,%d,%s,%ld\n", argv[1], argv[2], a, ANAME[a], AU[a]); if (getenv("AUD")) for (int a = 0; a < NCARDS; a++) if (STOP_[a]) printf("STOP,%s,%s,%s,%ld\n", argv[1], argv[2], F[a].name, STOP_[a]); if (getenv("UP") && yf) for (int a = 0; a < 4; a++) for (int b = 0; b < 3; b++) if (UP_[a][b][0]) printf("UP,%s,%d,%ld,%ld\n", (const char *[]){"nothing", "Veil without the mana", "Veil ready", "Bauble out"}[a], b, UP_[a][b][0], UP_[a][b][1]); fflush(stdout); }
}
