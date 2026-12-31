/* Liam's Doomsday deck, post-board, against the blue decks: real games with both sides playing. For sideboard questions.
 *
 *   clang++ -O3 -march=native -std=c++17 -o /tmp/duel/duel research/duel.cpp
 *   /tmp/duel/duel "Dimir Reanimator" veil 2000 1 [wait=0.35] [force=1] [defend=1] [first=1] [watch]
 *
 * clock.cpp plays them (their list, boarding, mulligans and turns). This file plays you, and everything they do on your turn.
 * You decide when to go by playing the rest of the game out many times against hands they could have. You never see their real hand. */
#define main clock_main
#include "clock.cpp"
#undef main

enum My : u8 { mDRS, mOracle, mDT, mDD, mPonder, mCruise, mUnearth, mBS, mConsider, mRitual, mDaze, mFoW, mMyst, mScour, mMox, mTS, mVeil, mBauble, mCarpet, mLurrus,
  mPool, mCavern, mSlick, mStrand, mDelta, mTarn, mSwamp, mSewers, mGrave, mRiver, mTomb, mCata, NMY };
static const char *NAME[NMY] = {"Deathrite", "Oracle", "Demonic Tutor", "Doomsday", "Ponder", "Treasure Cruise", "Unearth", "Brainstorm", "Consider", "Dark Ritual", "Daze", "Force of Will", "Mystical Tutor", "Thought Scour", "Chrome Mox", "Thoughtseize", "Veil", "Vexing Bauble", "Carpet", "Lurrus",
  "Breeding Pool", "Cavern", "Darkslick Shores", "Flooded Strand", "Polluted Delta", "Scalding Tarn", "Swamp", "Undercity Sewers", "Watery Grave", "Underground River", "Overgrown Tomb", "Verdant Catacombs"};
static const int COL[NMY] = {B | G, U, B, B, U, U, B, U, U, B, U, U, U, U, 0, B, G, 0, G, B};      /* Lurrus is white-black hybrid */
static bool land_(int c) { return c >= mPool; }
static bool fetch_(int c) { return c == mStrand || c == mDelta || c == mTarn || c == mCata; }
static bool finds(int f, int c) { return c == mGrave || c == mPool || c == mSewers || ((c == mSwamp || c == mTomb) && (f == mDelta || f == mCata)); }   /* Tarn and Strand need an Island (or Mountain, or Plains) */
static bool greenland(int c) { return c == mPool || c == mTomb; }
static bool blue_(int c) { return COL[c] & U && !land_(c); }
static bool instsorc(int c) { return !land_(c) && c != mDRS && c != mOracle && c != mMox && c != mBauble && c != mCarpet && c != mLurrus; }
static bool creature_(int c) { return c == mDRS || c == mOracle || c == mLurrus; }

struct MP { u8 mask, res; };                                 /* one mana to pay: a color or 0, and whether it's for a creature */
struct MS { u8 mask, kind, res, i; };                        /* a source: 0 land, 1 Mox, 2 Deathrite, 3 floating */
struct Me {
  u8 lib[64]; int n;                                         /* the top card is lib[n-1] */
  u8 hand[24]; int nh;
  u8 land[14], ltap[14]; int nl;
  u8 mox[6], mtap[6]; int nm;
  u8 dsick[5], dtap[5]; int nd;
  u8 fl[40]; int nf;                                         /* floating mana, by color */
  int bauble, btap, carpet, lurrus, recast;                  /* Lurrus: 0 companion zone, 1 hand, 2 in play, 3 gone. recast: used this turn */
  u8 gy[NMY]; int gyl;
  int life, turn, top, cp, lazy, lazyc, lazyf; bool landed, veiled, theycast, dd; int storm;
};
struct Par { double wait = 0.35; double force = 1; int defend = 1, bfirst = 0; double late = 0, adapt = 0.5; int lurrus = 1, anyveil = 0; int blank = 0, cblank = 0; double gland = 5.5, vval = 4.5;
  /* what they do. dz: how often they Daze your set-up spells. fd: how often they Force a tutor or Lurrus. pf: how often they counter Scour rather than wait for Unearth. bait: Daze when you can pay, to drain you
   * before a Force. kill: destroy or bounce Bauble (2: only while holding a free counterspell). hate: board in more cards that do. fc: how often they Force Carpet. disc: discard takes 0 your best card, 1 Doomsday first, 2 protection first.
   * yours. vhold: keep green up for Veil while you set up. sea: Force or Daze Harbinger of the Seas. swamp: how much more you want the basic against it. bhold: Bauble 0 as soon as you can, 1 only on the turn you go for Doomsday, 2 the same but only while you hold a Force you can use */
  double dz = 0.5, fd = 0.3, pf = 0.5, fc = 0; int bait = 1, kill = 1, hate = 0, disc = 0, vhold = 0, game1 = 0, sea = 1; double swamp = 0; int bhold = 0; int gwhen = 1; } P;   /* gland: how much you want a green land for Veil. gwhen: only once you have this many black sources. vval: how much you want Veil */   /* adapt: how often they hold up mana to pay for Daze or Force of Negation once your Bauble is out */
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
static int ygsize(const Me &m) { int k = 0; for (int i = 0; i < NMY; i++) k += m.gy[i]; return k; }
static int left_in(const Me &m, int c) { int k = 0; for (int i = 0; i < m.n; i++) k += m.lib[i] == c; return k; }
static void mix(Me &m) { for (int i = m.n - 1; i > 0; i--) std::swap(m.lib[i], m.lib[rnd(i + 1)]); m.top = 0; }
static bool fetch_out(Me &m, int c) { for (int i = 0; i < m.n; i++) if (m.lib[i] == c) { memmove(m.lib + i, m.lib + i + 1, m.n - i - 1); m.n--; return true; } return false; }
static bool deckout;
/* extra: not your draw for the turn, so Bowmasters sees it */
static int draw1(Me &m, S &s, bool extra = true) {
  if (!m.n) { deckout = true; return -1; } int c = m.lib[--m.n]; if (m.nh < 24) m.hand[m.nh++] = c; if (m.top) m.top--;
  if (extra && in_play(s, Orcish_Bowmasters)) { m.life -= in_play(s, Orcish_Bowmasters); army(s); } return c; }
static bool nullrod(const Me &m, const S &s) { return m.bauble || in_play(s, Vexing_Bauble); }   /* a Vexing Bauble is out: nobody's free spells work */

/* ------------------------------------------------------------------ your mana */
static int lmask(int c) { switch (c) { case mPool: return U | G; case mSlick: case mSewers: case mGrave: case mRiver: return U | B; case mTomb: return B | G; case mSwamp: return B; case mCavern: return ANY; } return 0; }
static int sources(const Me &m, const S &s, MS *o) {
  int k = 0; bool sea = in_play(s, Harbinger_of_the_Seas);
  for (int i = 0; i < m.nf; i++) o[k++] = {m.fl[i], 3, 0, (u8)i};
  for (int i = 0; i < m.nl; i++) if (!m.ltap[i]) { int c = m.land[i]; if (sea && c != mSwamp) o[k++] = {U, 0, 0, (u8)i}; else if (c == mCavern) o[k++] = {ANY, 0, 1, (u8)i}; else o[k++] = {(u8)lmask(c), 0, 0, (u8)i}; }
  for (int i = 0; i < m.nm; i++) if (!m.mtap[i]) o[k++] = {m.mox[i], 1, 0, (u8)i};
  int y = m.gyl; for (int i = 0; i < s.ngy; i++) y += is(s.gy[i], LAND);
  for (int i = 0; i < m.nd; i++) if (!m.dtap[i] && !m.dsick[i] && y > 0) { y--; o[k++] = {ANY - C, 2, 0, (u8)i}; }
  auto key = [](const MS &a) { return (a.kind == 3 ? 0 : a.kind == 2 ? 40 : 10) + (a.res ? 0 : bits(a.mask)); };
  std::stable_sort(o, o + k, [&](const MS &a, const MS &b) { return key(a) < key(b); });
  return k; }
static int gives(const MS &a, const MP &p) { int k = a.res && !p.res ? C : a.mask; return p.mask ? k & p.mask : 1; }
static bool match(const MS *o, int k, const MP *p, int np, int i, uint64_t used, u8 *use) {
  if (i == np) return true; int seen = -1;
  for (int j = 0; j < k; j++) if (!(used >> j & 1) && gives(o[j], p[i])) { int key = o[j].mask | o[j].res << 8 | (o[j].kind == 3) << 9; if (key == seen) continue; seen = key; use[i] = j; if (match(o, k, p, np, i + 1, used | 1ull << j, use)) return true; }
  return false; }
typedef std::vector<MP> Cost;
static bool affordable(const Me &m, const S &s, const Cost &c, uint64_t *used = nullptr, int pay = -1) {
  if (c.empty()) return true; MS o[80]; int k = sources(m, s, o); int np = c.size(); if (np > k || np > 20) return false;
  MP p[20]; int at_[20], q = 0; for (int pass = 0; pass < 2; pass++) for (int i = 0; i < np; i++) if ((c[i].mask != 0) == !pass) { p[q] = c[i]; at_[q++] = i; }
  u8 use[20]; if (!match(o, k, p, np, 0, 0, use)) return false;
  if (used) { *used = 0; for (int i = 0; i < np; i++) if (at_[i] < (pay < 0 ? np : pay)) *used |= 1ull << use[i]; }
  return true; }
static bool pay_up(Me &m, S &s, Cost c, const Cost &keep = {}) {   /* keep: mana you'd like to have left, most important first */
  int np = c.size(); uint64_t used = 0; Cost all = c; size_t kept = keep.size(); bool ok = false;
  for (;; kept--) { all = c; all.insert(all.end(), keep.begin(), keep.begin() + kept); if (affordable(m, s, all, &used, np)) { ok = true; break; } if (!kept) break; }
  if (!ok) return false; if (!np) return true;
  MS o[80]; int k = sources(m, s, o); u8 fl[40]; int nf = 0; bool gone_[40] = {0};
  for (int i = 0; i < k; i++) if (used >> i & 1) { if (o[i].kind == 0) { m.ltap[o[i].i] = 1; if (m.land[o[i].i] == mRiver && !in_play(s, Harbinger_of_the_Seas)) m.life--; } else if (o[i].kind == 1) m.mtap[o[i].i] = 1; else if (o[i].kind == 3) gone_[o[i].i] = true;
      else { m.dtap[o[i].i] = 1; bool did = false; for (int j = 0; j < s.ngy && !did; j++) if (is(s.gy[j], LAND)) { unbury(s, j); did = true; }   /* theirs first */
        for (int c2 : {mStrand, mTarn, mDelta, mSwamp, mSlick, mSewers, mCata, mRiver, mGrave, mCavern, mTomb, mPool}) if (!did && m.gy[c2]) { m.gy[c2]--; m.gyl--; did = true; } } }
  for (int i = 0; i < m.nf; i++) if (!gone_[i]) fl[nf++] = m.fl[i]; memcpy(m.fl, fl, nf); m.nf = nf; return true; }
static int spare(const Me &m, const S &s) { MS o[80]; return sources(m, s, o); }
static Cost cost_of(const Me &m, int c) {
  switch (c) { case mDRS: return {{B | G, 1}}; case mOracle: return {{U, 1}, {U, 1}}; case mDT: return {{B, 0}, {0, 0}}; case mDD: return {{B, 0}, {B, 0}, {B, 0}};
    case mPonder: case mBS: case mConsider: case mMyst: case mScour: return {{U, 0}}; case mUnearth: case mRitual: case mTS: return {{B, 0}}; case mVeil: if (P.blank) return Cost(30, MP{0, 0}); if (P.anyveil) return {{0, 0}}; return {{G, 0}}; case mCarpet: if (P.cblank) return Cost(30, MP{0, 0}); return {{G, 0}}; case mBauble: if (P.blank) return Cost(30, MP{0, 0}); return {{0, 0}};
    case mLurrus: return {{W | B, 1}, {W | B, 1}, {0, 1}}; case mCruise: { Cost k = {{U, 0}}; for (int i = ygsize(m); i < 7; i++) k.push_back({0, 0}); return k; } }
  return {}; }
static Cost operator+(Cost a, const Cost &b) { a.insert(a.end(), b.begin(), b.end()); return a; }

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
  if (land_(c)) { int L = m.nl; for (int i = 0; i < m.nh; i++) L += land_(m.hand[i]); L -= inhand; double v = L < 1 ? 11 : L < 2 ? 9 : L == 2 ? 6 : L == 3 ? 3.4 : 1; if (c == mCavern) v -= 2; if (c == mSwamp) v -= 0.6; if (c == mPool) v += (have(m, mVeil) || have(m, mCarpet)) && blacks(m) ? 1 : -1; if (fetch_(c)) v += 0.4; return v; }
  switch (c) {
    case mDD: return k ? 2.2 : 10; case mDT: return rdy ? 3 : 8.2; case mMyst: return rdy || have(m, mDT) ? 3 : 7.4;
    case mRitual: return blacks(m) + 2 * k < 3 ? 6.6 : 2.8;
    case mMox: return nullrod(m, s) ? 0.2 : m.nl < 3 ? 4.6 : 2.5;
    case mDRS: return m.turn <= 3 ? 6 : 3.4; case mPonder: return 4.6; case mBS: return 4.7; case mConsider: return 3.9; case mScour: return rdy ? 4.6 : 3.4; case mCruise: return ygsize(m) >= 5 ? 5 : 1.6;
    case mFoW: return dead ? 0.8 : k ? 4 : 7; case mDaze: return dead ? 0.5 : k ? 2 : m.turn <= 4 ? 4.2 : 2.4;
    case mVeil: return (k ? 3 : P.vval) * (green(m) ? 1 : 0.55); case mBauble: return k || m.bauble ? 2.4 : 7;
    case mTS: return 5; case mCarpet: return k || m.carpet ? 0.3 : isles(s) || m.turn < 2 ? 4.2 : 2; case mOracle: return 0.4; case mUnearth: return 0.6; case mLurrus: return 5; }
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
  if (cr && in_hand(s, Stern_Scolding) && omana(1, 0, false)) return {Stern_Scolding, 99, false};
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
static int my_island(const Me &m) { int b = -1; for (int i = 0; i < m.nl; i++) { int c = m.land[i]; if (c == mGrave || c == mPool || c == mSewers) if (b < 0 || (m.ltap[i] && !m.ltap[b])) b = i; } return b; }
/* Beat a spell of theirs: the counterspell on your spell, or removal on Oracle. veil: would Veil of Summer do it */
static bool answer(S &s, Me &m, const Cost &keep, int depth, bool veil, bool all) {
  if (veil && have(m, mVeil) && affordable(m, s, cost_of(m, mVeil))) { pay_up(m, s, cost_of(m, mVeil)); lose(m, mVeil); m.storm++; ST.veil++; au(A_VCAST); USED |= !imagine && P_card == mVeil; SAY("      you cast Veil of Summer\n");
    if (fight(s, m, mVeil, keep, depth + 1)) { ST.veilres++; au(A_VRES); m.veiled = true; yard(m, mVeil); if (m.theycast) draw1(m, s); return true; } yard(m, mVeil); }
  if (!all || nullrod(m, s)) return false;
  if (have(m, mDaze) && om.empty() && my_island(m) >= 0) { int i = my_island(m); lose(m, mDaze); m.storm++; u8 l = m.land[i]; m.nl--; m.land[i] = m.land[m.nl]; m.ltap[i] = m.ltap[m.nl]; m.hand[m.nh++] = l; yard(m, mDaze); SAY("      you Daze it\n"); if (fight(s, m, mDaze, keep, depth + 1)) return true; }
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
static const u16 KILLS[] = {Fatal_Push, Swords_to_Plowshares, Lightning_Bolt, Galvanic_Blast, Snuff_Out};
static bool oracle_trigger(S &s, Me &m) {                    /* Oracle is in play and its ability is on the stack */
  if (in_hand(s, Stifle) && omana(1, 0, false)) { they_lose(s, Stifle); omana(1, 0, true); m.theycast = true; SAY("      they Stifle the Oracle trigger\n"); if (nullrod(m, s) || !answer(s, m, {}, 0, false, true)) return false; }
  if (m.n > 0) for (int k : KILLS) if (in_hand(s, k) && ocolor(F[k].pip[0], F[k].mv > 1 ? 1 : 0, false)) { ocolor(F[k].pip[0], F[k].mv > 1 ? 1 : 0, true); they_lose(s, k); m.theycast |= k == Fatal_Push; SAY("      they use %s on Oracle\n", F[k].name); if (!answer(s, m, {}, 0, k == Fatal_Push, true)) return false; }
  if (m.n > 0 && !nullrod(m, s) && in_hand(s, Pyrokinesis) && pitchable(s, Pyrokinesis, R)) { they_lose(s, Pyrokinesis); pitch(s, R); SAY("      they Pyrokinesis Oracle\n"); if (!answer(s, m, {}, 0, false, true)) return false; }
  return m.n <= 2; }
/* One thing you can do after Doomsday */
struct Act { u8 kind, a, b; };                               /* 0 cast (a), 1 crack Bauble, 2 Mox (imprint a), 3 land (a), 4 Veil to draw */
struct Seq { Act a[10]; int n; };
static int bow;                                              /* their Bowmasters in play: each hits you when you draw */
static void act_draw(Me &m) { if (!m.n) return; m.hand[m.nh++] = m.lib[--m.n]; m.life -= bow; }
/* If nothing gets countered, is there a win this turn? Fills in the plays. */
static int nodes;
static bool win_now(const Me &m, const S &s, Seq &q, int depth) {
  if (++nodes > 4000 || depth > 8 || m.life <= 0) return false; bow = in_play(s, Orcish_Bowmasters);
  auto go = [&](Me &t, Act a) { q.a[q.n++] = a; if (win_now(t, s, q, depth + 1)) return true; q.n--; return false; };
  bool rod = nullrod(m, s);
  if (m.n <= 2 && have(m, mOracle) && affordable(m, s, cost_of(m, mOracle))) { q.a[q.n++] = {0, mOracle, 0}; return true; }
  if (m.n <= 2 && have(m, mUnearth) && m.gy[mOracle] && affordable(m, s, cost_of(m, mUnearth))) { q.a[q.n++] = {0, mUnearth, 0}; return true; }
  int sp = spare(m, s); if (!m.landed) for (int c : {mCavern, mGrave, mRiver, mSlick, mTomb, mPool, mSwamp}) if (have(m, c)) { if (c == mSlick && m.nl > 2) continue; Me t = m; lose(t, c); t.land[t.nl] = c; t.ltap[t.nl++] = 0; t.landed = true; if (go(t, {3, (u8)c, 0})) return true; }
  if (!rod && have(m, mMox) && m.nh > 1) for (int c = 0; c < mPool; c++) if (have(m, c) && COL[c] && c != mOracle) { bool dup = false; for (int d = 0; d < c; d++) if (have(m, d) && COL[d] == COL[c] && value(m, s, d, true) <= value(m, s, c, true) && d != mOracle && d != mScour && d != mUnearth) dup = true; if (dup) continue; Me t = m; lose(t, mMox); lose(t, c); t.mox[t.nm] = COL[c]; t.mtap[t.nm++] = 0; if (go(t, {2, (u8)c, 0})) return true; }
  if (!sp) return false;
  if (have(m, mRitual)) { Me t = m; S u = s; if (pay_up(t, u, cost_of(m, mRitual))) { lose(t, mRitual); for (int i = 0; i < 3; i++) t.fl[t.nf++] = B; if (go(t, {0, mRitual, 0})) return true; } }
  if (m.n >= 2 && have(m, mScour)) { Me t = m; S u = s; if (pay_up(t, u, cost_of(m, mScour))) { lose(t, mScour); for (int i = 0; i < 2; i++) t.gy[t.lib[--t.n]]++; act_draw(t); if (go(t, {0, mScour, 0})) return true; } }
  if (m.n >= 1 && have(m, mConsider)) for (int k = 0; k < 2; k++) { if (k && m.n < 2) break; Me t = m; S u = s; if (!pay_up(t, u, cost_of(m, mConsider))) break; lose(t, mConsider); if (k) t.gy[t.lib[--t.n]]++; act_draw(t); if (go(t, {0, mConsider, (u8)k})) return true; }
  if (m.n >= 1 && m.bauble && !m.btap) { Me t = m; S u = s; if (pay_up(t, u, {{0, 0}})) { t.bauble--; if (t.bauble) t.btap = 0; t.gy[mBauble]++; act_draw(t); if (go(t, {1, 0, 0})) return true; } }
  if (m.n >= 1 && have(m, mVeil) && m.theycast) { Me t = m; S u = s; if (pay_up(t, u, cost_of(m, mVeil))) { lose(t, mVeil); act_draw(t); if (go(t, {4, 0, 0})) return true; } }
  if (m.n >= 1 && m.lurrus == 2 && !m.recast && m.gy[mBauble] && !m.bauble) { Me t = m; S u = s; if (pay_up(t, u, {{0, 0}})) { t.recast = 1; t.gy[mBauble]--; t.bauble = 1; t.btap = 0; if (go(t, {5, 0, 0})) return true; } }
  if (have(m, mBauble)) { Me t = m; S u = s; if (sp >= 4 && pay_up(t, u, {{0, 0}})) { lose(t, mBauble); t.bauble++; if (go(t, {0, mBauble, 0})) return true; } }
  if (m.n >= 1 && have(m, mPonder)) for (int k = 0; k < std::min(3, m.n); k++) { Me t = m; S u = s; if (!pay_up(t, u, cost_of(m, mPonder))) break; lose(t, mPonder); std::swap(t.lib[t.n - 1], t.lib[t.n - 1 - k]); act_draw(t); if (go(t, {0, mPonder, (u8)k})) return true; }
  if (m.n >= 3 && have(m, mBS)) { Me t = m; S u = s; if (pay_up(t, u, cost_of(m, mBS))) { lose(t, mBS); for (int i = 0; i < 3; i++) act_draw(t);
      for (int a = 0; a < NMY; a++) if (have(t, a)) for (int b = 0; b < NMY; b++) if (have(t, b) > (a == b)) { if (a != mOracle && b != mOracle && !t.gy[mOracle] && !have(t, mOracle)) continue; Me v = t; lose(v, a); lose(v, b); v.lib[v.n++] = b; v.lib[v.n++] = a; if (go(v, {0, mBS, (u8)(a << 0)})) { q.a[depth].kind = 6; q.a[depth].a = a; q.a[depth].b = b; return true; } } } }
  return false; }

/* The pile, top card first. S Scour, N Consider, C Cavern, O Oracle, E Unearth, M Mox, F Force, V Veil, L Watery Grave, K Bauble */
static const char *PILES[] = {"SCOEO", "NOECO", "SOFEO", "NOEFO", "OCEOF", "OFEOC", "SEOMO", "SEOCO", "OECOF", "SOVEO", "OCOLF"};
static int pile_card(char c) { switch (c) { case 'S': return mScour; case 'N': return mConsider; case 'C': return mCavern; case 'O': return mOracle; case 'E': return mUnearth; case 'M': return mMox; case 'F': return mFoW; case 'V': return mVeil; case 'L': return mGrave; } return mBauble; }
static bool build(const Me &m, const char *p, Me &t) {
  t = m; int av[NMY]; for (int c = 0; c < NMY; c++) av[c] = left_in(m, c) + m.gy[c]; u8 l[5];
  for (int i = 0; i < 5; i++) { int c = pile_card(p[i]); if (av[c] <= 0) { if (c == mScour || c == mConsider || c == mMox || c == mUnearth || (c == mOracle && i < 4 && !av[mOracle] && !have(m, mOracle))) return false; bool ok = false; for (int d : {mGrave, mDaze, mFoW, mSlick, mDelta, mSwamp, mBS, mRitual}) if (av[d] > 0) { c = d; ok = true; break; } if (!ok) return false; } av[c]--; l[4 - i] = c; }
  memcpy(t.lib, l, 5); t.n = 5; memset(t.gy, 0, sizeof t.gy); t.gyl = 0; t.top = 5; return true; }

static bool their_turn(S &s, Me &m);
static void untap_me(Me &m, S &s) {
  m.turn++; memset(m.ltap, 0, sizeof m.ltap); memset(m.mtap, 0, sizeof m.mtap); memset(m.dtap, 0, sizeof m.dtap); memset(m.dsick, 0, sizeof m.dsick); m.nf = m.cp = 0; m.lazy = 0; m.btap = 0; m.landed = m.veiled = m.theycast = false; m.recast = 0; m.storm = 0; (void)s; }
static void carpet_mana(Me &m, const S &s, int k) { m.cp += k * isles(s); }     /* each Carpet's mana is all one color, picked when you use it */
static void paint(Me &m, int col) { for (; m.cp > 0; m.cp--) if (m.nf < 9) m.fl[m.nf++] = col; }
/* Play out your turn after Doomsday. True if the game is over (win_ says who won). */
static bool dd_turn(S &s, Me &m) {
  if (m.cp) { int col = in_play(s, Harbinger_of_the_Seas) ? B : have(m, mVeil) ? G : U; for (int c : {U, B, G}) { Me x = m; paint(x, c); Seq q; q.n = 0; nodes = 0; if (win_now(x, s, q, 0)) { col = c; if (c != U || !have(m, mVeil)) break; } } paint(m, col); }
  for (int go = 0; go < 14; go++) {
    Seq q; q.n = 0; nodes = 0; Act a;
    if (win_now(m, s, q, 0)) a = q.a[0];
    else if (have(m, mScour) && m.n == 4 && spare(m, s) == 1 && affordable(m, s, cost_of(m, mScour)) && m.lib[1] == mUnearth && m.lib[2] == mOracle) a = {0, mScour, 0};   /* only one mana: half the win now, half next turn */
    else return false;
    switch (a.kind) {
      case 1: pay_up(m, s, {{0, 0}}); m.bauble--; m.gy[mBauble]++; ST.crack++; SAY("    crack Vexing Bauble\n"); draw1(m, s); break;
      case 2: lose(m, mMox); lose(m, a.a); m.storm++; m.mox[m.nm] = COL[a.a]; m.mtap[m.nm++] = 0; SAY("    Chrome Mox, exiling %s\n", NAME[a.a]); break;
      case 3: lose(m, a.a); m.land[m.nl] = a.a; m.ltap[m.nl++] = 0; m.landed = true; SAY("    play %s\n", NAME[a.a]); break;
      case 4: pay_up(m, s, cost_of(m, mVeil)); lose(m, mVeil); m.storm++; SAY("    Veil of Summer, to draw\n"); if (fight(s, m, mVeil, {})) { m.veiled = true; draw1(m, s); } break;
      case 5: pay_up(m, s, {{0, 0}}); m.recast = 1; m.gy[mBauble]--; SAY("    Lurrus: Vexing Bauble\n"); if (fight(s, m, mBauble, {})) m.bauble = 1; else m.gy[mBauble]++; break;
      default: { int c = a.kind == 6 ? mBS : a.a; bool cav = c == mOracle && false; Cost keep; if (have(m, mVeil)) keep.push_back({G, 0});
        if (c == mOracle) for (int i = 0; i < m.nl; i++) if (m.land[i] == mCavern && !m.ltap[i] && !in_play(s, Harbinger_of_the_Seas)) { Me t = m; S u = s; t.ltap[i] = 1; if (pay_up(t, u, {{U, 1}})) { m = t; s = u; cav = true; break; } }
        if (!cav) pay_up(m, s, cost_of(m, c), keep); lose(m, c); m.storm++; SAY("    cast %s%s\n", NAME[c], cav ? " with Cavern" : "");
        if (c == mRitual) { yard(m, c); for (int i = 0; i < 3; i++) m.fl[m.nf++] = B; break; }
        if (c == mUnearth) { bool shut = false; for (int i = 0; i < s.np; i++) if (s.p[i].c == Deathrite_Shaman && !s.p[i].tap && !s.p[i].sick) { bool g = ocolor(G, 0, false); if (g) { ocolor(G, 0, true); s.p[i].tap = 1; shut = true; SAY("      their Deathrite exiles Oracle\n"); break; } }
          if (!shut && in_hand(s, Surgical_Extraction) && !nullrod(m, s)) { they_lose(s, Surgical_Extraction); SAY("      Surgical Extraction on Oracle\n"); m.theycast = true; if (!answer(s, m, {}, 0, false, true)) { shut = true; Me t = m; m.n = 0; for (int i = 0; i < t.n; i++) if (t.lib[i] != mOracle) m.lib[m.n++] = t.lib[i]; while (have(m, mOracle)) lose(m, mOracle); m.gy[mOracle] = 1; } }
          if (shut) { m.gy[mOracle]--; yard(m, mUnearth); break; } }
        double will = c == mScour ? P.pf : 1; if (!cav && !fight(s, m, c, keep, 0, will)) { yard(m, c); SAY("      countered\n"); break; }
        if (c == mOracle) { if (oracle_trigger(s, m)) { win_ = true; return true; } break; }
        if (c == mUnearth) { if (!m.gy[mOracle]) { yard(m, c); break; } m.gy[mOracle]--; yard(m, c); if (oracle_trigger(s, m)) { win_ = true; return true; } break; }
        if (c == mBauble) { m.bauble++; break; }
        yard(m, c);
        if (c == mScour) { for (int i = 0; i < 2 && m.n; i++) yard(m, m.lib[--m.n]); draw1(m, s); }
        else if (c == mConsider) { int k = 0; for (int j = 1; j >= 0; j--) { Me x = m; if (j && x.n) x.gy[x.lib[--x.n]]++; bow = in_play(s, Orcish_Bowmasters); act_draw(x); Seq z; z.n = 0; nodes = 0; if (win_now(x, s, z, 0)) k = j; } if (k && m.n) yard(m, m.lib[--m.n]); draw1(m, s); }   /* Veil can have drawn a card since: look again */
        else if (c == mPonder) { if (m.n) std::swap(m.lib[m.n - 1], m.lib[m.n - 1 - std::min<int>(a.b, m.n - 1)]); draw1(m, s); }
        else if (c == mBS) { for (int i = 0; i < 3 && m.n; i++) draw1(m, s); if (have(m, a.a) && have(m, a.b) > (a.a == a.b)) { lose(m, a.a); lose(m, a.b); m.lib[m.n++] = a.b; m.lib[m.n++] = a.a; } }
      } }
    if (m.life <= 0 || deckout) return true; }
  return false; }
static bool finish(S &s, Me &m, int turns); static void sleep_(); static void wake();
static void sampled(S &s, bool early_);
/* Doomsday resolved. Choose the pile: a win this turn if there is one, else the one that wins most often. */
static bool resolve(S &s, Me &m, bool deep) {
  m.life -= (m.life + 1) / 2; m.dd = true; yard(m, mDD); s.dd = 1; int best = -1; double bv = -1; Me t; SAY("    Doomsday resolves. %d life\n", m.life);
  for (int i = 0; i < (int)(sizeof PILES / sizeof *PILES); i++) { if (!build(m, PILES[i], t)) continue; Seq q; q.n = 0; nodes = 0; bool now = win_now(t, s, q, 0); double v = now ? 2 - 0.01 * i : i < 4 ? 1 - 0.01 * i : 0.1;
    if (deep) { bool was = talk; talk = false; sleep_(); auto om0 = om; int w = 0, K = 40; int kn = nknown; u16 k0[24]; memcpy(k0, KNOWN, sizeof k0); int cu = ctr_used; auto st = ST; for (int k = 0; k < K; k++) { S u = s; Me x = t; sampled(u, false); win_ = deckout = false; w += finish(u, x, 6) && win_; om = om0; nknown = kn; memcpy(KNOWN, k0, sizeof k0); } v = (double)w / K + 1e-3 * v; talk = was; wake(); ctr_used = cu; ST = st; win_ = deckout = false; }
    if (v > bv) { bv = v; best = i; } }
  if (best < 0) { SAY("    no pile\n"); return false; }
  build(m, PILES[best], t); m = t; if (talk) { printf("    pile:"); for (int i = 4; i >= 0; i--) printf(" %s%s", NAME[m.lib[i]], i ? "," : "\n"); }
  return true; }
/* From after Doomsday to the end. True when it's over: win_ says if you won */
static bool finish(S &s, Me &m, int turns) {
  for (int go = 0; go < turns; go++) {
    if (dd_turn(s, m)) return true;
    if (!their_turn(s, m)) return true;
    untap_me(m, s); if (!m.n) { deckout = true; return true; } draw1(m, s, false); if (m.carpet) carpet_mana(m, s, m.carpet); }
  return true; }

/* ------------------------------------------------------------------ their turn. False if you're dead */
static bool their_turn(S &s, Me &m) {
  static const u16 FREE0[] = {Chrome_Mox, Mox_Opal, Mox_Jasper, Mishras_Bauble, Urzas_Bauble, Ornithopter, Tormods_Crypt, Engineered_Explosives, Surgical_Extraction};
  static const u16 UP[] = {Stifle, Stern_Scolding, Spell_Pierce, Flusterstorm};
  u16 spent[8]; int nsp = 0; auto tapland = [&](int k) { while (k-- > 0 && s.nl && nsp < 8) { int w = 0; for (int i = 1; i < s.nl; i++) if (bits(F[ID(s.land[i])].mask) < bits(F[ID(s.land[w])].mask)) w = i; spent[nsp++] = s.land[w]; s.land[w] = s.land[--s.nl]; } };   /* the mana they spend on the plays below */
  /* removal goes on your Deathrite */
  for (int k : {Fatal_Push, Swords_to_Plowshares, Lightning_Bolt, Bloodchiefs_Thirst}) if (m.nd && in_hand(s, k) && (s.nl || k != Bloodchiefs_Thirst) && s.nl && rnd(100) < 75) { they_lose(s, k); m.nd--; if (k != Swords_to_Plowshares) yard(m, mDRS); else m.life++; SAY("    they %s your Deathrite\n", F[k].name); tapland(1); break; }
  u16 st[24]; int ns = 0; auto stash = [&](int c) { while (in_hand(s, c) && ns < 24) { take(s, c); st[ns++] = c; } };
  { bool act = false; MS o[80]; int k = sources(m, s, o); bool g = false; for (int i = 0; i < k; i++) g |= o[i].kind != 2 && (o[i].mask & G) && !o[i].res; for (int i = 0; i < m.nd; i++) act |= !m.dtap[i]; if (act && g) stash(Reanimate); }
  HOLD = 0; hold = 0; for (int c : UP) if (in_hand(s, c) && s.nl >= (c == Stifle ? 1 : 2)) { HOLD = c; hold = 1; break; }
  if (m.bauble && P.kill && (P.kill == 1 || free_counter(s, false))) for (auto &b : BUST) if (in_hand(s, b.c) && s.nl - 0 >= b.mana) { bool ok = !b.color; for (int i = 0; i < s.nl; i++) ok |= (F[ID(s.land[i])].mask & b.color) != 0; if (!ok) continue;
      they_lose(s, b.c); au(A_BKILL); SAY("    they use %s on Bauble\n", F[b.c].name); lose_bauble(s, m, b.bounce); tapland(b.mana); break; }
  u16 aside[3]; int na = 0; if (m.bauble) { int need = in_hand(s, Force_of_Negation) && s.nl >= 4 ? 3 : in_hand(s, Daze) && s.nl >= 3 ? 2 : 0; if (need && F01() < P.adapt) for (int i = s.nl; i-- && na < need;) if ((F[ID(s.land[i])].mask & U)) { aside[na++] = s.land[i]; s.land[i] = s.land[--s.nl]; } }
  if (m.bauble) for (int c : FREE0) stash(c);
  early = m.nl > 0; bool play1 = s.turn == 0 && m.turn == 0; S was = s; uint64_t r0 = rs[0], r1 = rs[1]; int c0 = s.cum, d0 = s.disc, t0 = s.stripped, best = turn(s, !play1);
  /* Force or Daze the card that would win them the game */
  for (int tries = 0; tries < 3; tries++) { bool lethal = best - c0 >= m.life, bmb = bomb(s) && !bomb(was), sea = P.sea && in_play(s, Harbinger_of_the_Seas) && !in_play(was, Harbinger_of_the_Seas) && in_hand(was, Harbinger_of_the_Seas); if (!lethal && !bmb && !sea) break; int key = -1; for (int c : {Reanimate, Show_and_Tell, Sneak_Attack, Underworld_Breach, Omniscience}) if (in_hand(was, c) && !in_hand(s, c)) { key = c; break; }
    if (key < 0) for (int c : {Reanimate, Show_and_Tell, Sneak_Attack, Underworld_Breach}) if (in_hand(was, c) && lethal) { key = c; break; }
    if (key < 0 && sea) key = Harbinger_of_the_Seas;
    bool rod = nullrod(m, was); int p = least_mine(m, s, blue_, mFoW); if (key < 0 || rod) break; bool fow = have(m, mFoW) && p >= 0, dz = have(m, mDaze) && my_island(m) >= 0 && (int)left_n < 1; if (!fow && !dz) break;
    if (dz) { int i = my_island(m); lose(m, mDaze); yard(m, mDaze); m.hand[m.nh++] = m.land[i]; m.nl--; m.land[i] = m.land[m.nl]; m.ltap[i] = m.ltap[m.nl]; } else { lose(m, mFoW); lose(m, p); yard(m, mFoW); m.life--; }
    SAY("    you %s their %s\n", dz ? "Daze" : "Force", F[key].name);
    if (in_hand(was, Force_of_Will) && pitchable(was, Force_of_Will, U)) { they_lose(was, Force_of_Will); pitch(was, U); if (key == Reanimate || true) { SAY("    they Force back\n"); s = was; rs[0] = r0; rs[1] = r1; best = turn(s, !play1); continue; } }
    they_lose(was, key); s = was; rs[0] = r0; rs[1] = r1; best = turn(s, !play1); }
  hold = 0; early = 0; for (int i = 0; i < nsp; i++) s.land[s.nl++] = spent[i]; for (int i = 0; i < na; i++) { s.land[s.nl++] = aside[i]; if (left_n < 27) left_m[left_n++] = {(u8)F[ID(aside[i])].mask, K_LAND, 0}; } for (int i = 0; i < ns; i++) if (s.nh < 24) s.hand[s.nh++] = st[i];
  om.clear(); for (int i = 0; i < left_n; i++) if (left_m[i].kind != K_FLOAT) om.push_back(left_m[i]);
  if (talk) { printf("  their turn %d: ", s.turn); printf("%d damage, %d lands, %d up, %d cards; in play:", s.cum - c0, s.nl, (int)om.size(), s.nh); for (int i = 0; i < s.np; i++) printf(" %s", F[s.p[i].c].name); printf(" | hand:"); for (int i = 0; i < s.nh; i++) printf(" %s,", F[ID(s.hand[i])].name); printf("\n"); }
  if (best - c0 >= m.life) { SAY("  they kill you\n"); return false; }
  m.life -= s.cum - c0; if (m.life <= 0) return false;
  int disc = s.disc - d0; au(A_DISC, disc); if (m.bauble) au(A_DISC_BOUT, disc); if (disc && veil_ready(m, s)) { go_green(m, s); { au(A_DISC_VEIL, disc); USED |= !imagine && P_card == mVeil; } pay_up(m, s, cost_of(m, mVeil)); lose(m, mVeil); yard(m, mVeil); draw1(m, s); SAY("    Veil of Summer stops their discard\n"); disc = 0; }
  while (disc-- > 0 && m.nh) { int w = -1; double v = -1; for (int i = 0; i < m.nh; i++) { if (land_(m.hand[i])) continue; int hc = m.hand[i]; double x = value(m, s, hc, true); bool ddh = have(m, mDD) > 0; if (P.disc == 1) x += hc == mDD ? 20 : !ddh && (hc == mDT || hc == mMyst) ? 15 : 0; if (P.disc == 2) x += hc == mVeil || hc == mBauble || (hc == mFoW && !nullrod(m, s)) ? 20 : 0; if (x > v) { v = x; w = m.hand[i]; } } if (w >= 0) { au(A_DISC_TOOK); lose(m, w); yard(m, w); SAY("    they make you discard %s\n", NAME[w]); } }
  for (int k = s.stripped - t0; k > 0 && m.nl; k--) { int b = 0; for (int i = 1; i < m.nl; i++) if (bits(lmask(m.land[i])) * 2 + greenland(m.land[i]) > bits(lmask(m.land[b])) * 2 + greenland(m.land[b])) b = i; SAY("    Strip Mine on %s\n", NAME[m.land[b]]); yard(m, m.land[b]); m.nl--; m.land[b] = m.land[m.nl]; m.ltap[b] = m.ltap[m.nl]; }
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
  bool tap = c == mSewers || (c == mSlick && m.nl > 2); if (c == mGrave || c == mPool || c == mTomb) m.life -= 2; m.land[m.nl] = c; m.ltap[m.nl++] = tap; (void)in_dd;
  if (c == mSewers && m.n) { int t = m.lib[m.n - 1]; if (!m.dd && value(m, s, t, false) < 3.3) { m.n--; yard(m, t); if (m.top) m.top--; } } }
static void land_drop(Me &m, S &s, int c, int to) {
  lose(m, c); m.landed = true; SAY("    play %s%s%s\n", NAME[c], fetch_(c) ? " for " : "", fetch_(c) ? NAME[to] : "");
  if (fetch_(c)) { m.life--; yard(m, c); if (fetch_out(m, to)) { mix(m); if (in_hand(s, Stifle) && omana(1, 0, false) && m.nl < 3) { they_lose(s, Stifle); omana(1, 0, true); m.theycast = true; SAY("      they Stifle the fetch\n"); if (nullrod(m, s) || !have(m, mDaze) || !om.empty() || my_island(m) < 0) { m.lib[m.n++] = to; mix(m); return; } int i = my_island(m); lose(m, mDaze); yard(m, mDaze); m.hand[m.nh++] = m.land[i]; m.nl--; m.land[i] = m.land[m.nl]; m.ltap[i] = m.ltap[m.nl]; SAY("      you Daze it\n"); } enter_mine(m, s, to); if (!m.ltap[m.nl - 1]) { m.lazy = m.nl; m.lazyc = to; m.lazyf = c; } } }
  else enter_mine(m, s, c); }
static Cost keeping(const Me &m, const Cfg &c) {             /* mana you want left once Doomsday is cast */
  Cost a, b; for (int i = 0; i < std::min(1, have(m, mVeil)); i++) a.push_back(cost_of(m, mVeil)[0]); a.push_back({0, 0}); if (m.bauble) a.pop_back();
  b = {{U, 0}, {B, 0}}; if (!have(m, mScour)) b.push_back({U, 0}); return c.order ? b + a : a + b; }
/* Try to cast Doomsday this way. -1: you can't pay for it. 0: it didn't resolve. 1: it did */
static int attempt(S &s, Me &m, const Cfg &c, bool deep) {
  if (c.land >= 0) land_drop(m, s, c.land, c.to);
  if (c.mox) { if (nullrod(m, s)) return -1; int w = -1; double v = 99; for (int i = 0; i < m.nh; i++) { int x = m.hand[i]; if (land_(x) || !COL[x] || !(COL[x] & B || c.mox == 2)) continue; if (c.mox == 2 && !(COL[x] & U)) continue; if (x == mDD && have(m, mDD) < 2) continue; if (x == mRitual && have(m, mRitual) <= c.rit) continue; if (x == mDT && !have(m, mDD)) continue; double y = value(m, s, x, true); if (y < v) { v = y; w = x; } } if (w < 0) return -1;
    lose(m, mMox); lose(m, w); m.storm++; m.mox[m.nm] = COL[w]; m.mtap[m.nm++] = 0; SAY("    Chrome Mox, exiling %s\n", NAME[w]); }
  if (!c.carpet) paint(m, c.col);
  Cost dd = cost_of(m, mDD), keep = keeping(m, c);
  /* what's still to be paid, with each Ritual turning one black into three */
  auto rest = [&](int rit, bool need_dt) { Cost k; int b = 3 + (need_dt ? 1 : 0), g = need_dt ? 1 : 0; for (int i = 0; i < rit; i++) b -= 2; if (b < 0) { g = std::max(0, g + b); b = 0; } if (rit) b = std::max(b, 1); for (int i = 0; i < b; i++) k.push_back({B, 0}); for (int i = 0; i < g; i++) k.push_back({0, 0}); return k; };
  bool dt = !have(m, mDD); if (dt && !have(m, mDT)) return -1;
  if (c.carpet) { if (!pay_up(m, s, cost_of(m, mCarpet), rest(c.rit, dt))) return -1; lose(m, mCarpet); m.storm++; SAY("    Carpet of Flowers\n"); if (fight(s, m, mCarpet, rest(c.rit, dt), 0, P.fc)) { m.carpet++; if (isles(s)) SAY("    (%d %s mana from it in the second main phase)\n", isles(s), c.col == G ? "green" : c.col == U ? "blue" : "black"); carpet_mana(m, s, 1); paint(m, c.col); } else yard(m, mCarpet); }
  if (c.bauble) { if (!pay_up(m, s, cost_of(m, mBauble), rest(c.rit, dt))) return -1; lose(m, mBauble); m.storm++; ST.baub++; SAY("    Vexing Bauble\n"); if (fight(s, m, mBauble, rest(c.rit, dt), 0, P.force)) { m.bauble++; ST.baubres++; } else yard(m, mBauble); }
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
  int n = 0; if (m.landed) return 0; for (int c = mPool; c < NMY; c++) if (have(m, c)) { if (!fetch_(c)) { o[n++] = {c, c}; continue; }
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
  std::sort(v.begin(), v.end()); int top = std::min(n, 6); for (int i = 0; i < top; i++) run(v[i].second, 24);
  std::vector<std::pair<double, int>> z; for (int i = 0; i < top; i++) { int q = v[i].second; z.push_back({-(double)w[q] / tr[q], q}); } std::sort(z.begin(), z.end()); int b = z[0].second; w[b] = tr[b] = 0; run(b, 50);
  out = all[b]; return (double)w[b] / tr[b]; }
static double survive(const S &s, const Me &m) { Keep K; int a = 0, N = 16; bool f = fresh(s); for (int i = 0; i < N; i++) { S u = s; Me x = m; sampled(u, f); a += their_turn(u, x); K.back(); } return (a + 0.5) / (N + 0.5); }

/* ------------------------------------------------------------------ setting up */
static double land_score(const Me &m, const S &s, int c, int to) {
  int b = blacks(m), u = 0; for (int i = 0; i < m.nl; i++) u += (lmask(m.land[i]) & U) && m.land[i] != mCavern; int k = lmask(to); bool g = green(m, false), wantg = have(m, mVeil) || have(m, mCarpet); double v = 0;
  if (to == mCavern) v = -1.5; else { if (k & B) v += b == 0 ? 6 : b < 3 ? 3 : 0.5; if (k & U) v += u == 0 ? 5 : 1; if (k & G) v += !g && wantg && (b || u) && b + have(m, mRitual) >= P.gwhen ? P.gland : 0.5; }
  if (to == mSewers || (to == mSlick && m.nl > 2)) { bool one = false; for (int i = 0; i < m.nh; i++) one |= !land_(m.hand[i]) && m.hand[i] != mDaze && m.hand[i] != mFoW && m.hand[i] != mOracle && m.hand[i] != mDD && m.hand[i] != mUnearth; v += one ? -4 : 0.8; }
  if (to == mGrave || to == mPool || to == mTomb) v -= 0.5; if (c == mSlick) v += m.nl < 3 ? 1.2 : 0; if (fetch_(c)) { v -= 0.2; if ((m.nd || have(m, mDRS)) && !m.gyl) v += 2.5; if (have(m, mBS) && m.nl) v -= 0.8; }
  if (to == mSwamp && (deck == 7 || deck == 15)) v += P.swamp; if (in_play(s, Harbinger_of_the_Seas)) v = to == mSwamp ? 9 : 1; return v; }
static void ponder(Me &m, S &s) { int k = std::min(3, m.n); double b = -1; int w = 0; for (int i = 0; i < k; i++) { double v = value(m, s, m.lib[m.n - 1 - i], false); if (v > b) { b = v; w = i; } } if (b < 5) mix(m); else { std::swap(m.lib[m.n - 1], m.lib[m.n - 1 - w]); m.top = k; } draw1(m, s); }
static void brainstorm(Me &m, S &s) { for (int i = 0; i < 3; i++) draw1(m, s); int k = 0; for (int i = 0; i < 2 && m.nh; i++) { int w = least_mine(m, s); lose(m, w); m.lib[m.n++] = w; k++; } m.top = k; }
static void look1(Me &m, S &s) { if (m.n && value(m, s, m.lib[m.n - 1], false) < 3.6) { yard(m, m.lib[--m.n]); if (m.top) m.top--; } }
/* One play to set up. False when there's nothing left worth doing. */
static bool setup(S &s, Me &m) {
  struct O { double v; int c, how; } b = {0, -1, 0}; bool rdy = have(m, mDD); if (m.cp) paint(m, in_play(s, Harbinger_of_the_Seas) ? B : have(m, mPonder) || have(m, mBS) || have(m, mConsider) || have(m, mMyst) || have(m, mCruise) ? U : B); bool vh = P.vhold && veil_ready(m, s); auto can = [&](int c) { if (!affordable(m, s, cost_of(m, c))) return false; if (!vh) return true; Me x = m; S u = s; pay_up(x, u, cost_of(m, c), {{G, 0}}); return veil_ready(x, u); };
  auto add = [&](double v, int c, int how = 0) { if (v > b.v) b = {v, c, how}; };
  bool brew = have(m, mBS) && !m.landed && m.nl && (have(m, mStrand) || have(m, mDelta) || have(m, mTarn) || have(m, mCata)) && can(mBS) && !(have(m, mVeil) && false);
  if (brew && m.turn > 1) add(20, mBS);
  if (!m.landed) { Cfg o[16]; int n = land_options(m, o); double v = -99; int w = -1; for (int i = 0; i < n; i++) { double x = land_score(m, s, o[i].land, o[i].to); if (x > v) { v = x; w = i; } } if (w >= 0 && b.c < 0) { land_drop(m, s, o[w].land, o[w].to); return true; } }
  if (have(m, mTS) && can(mTS)) add(9, mTS);
  if (have(m, mDRS) && can(mDRS) && m.nd < 2) add(m.turn <= 4 ? 8 : 4.8, mDRS);
  if (have(m, mBauble) && !m.bauble && can(mBauble) && !(P.bhold == 1 || (P.bhold == 2 && have(m, mFoW) && least_mine(m, s, blue_, mFoW) >= 0))) { if (have(m, mMox) && !nullrod(m, s) && m.nl < 3) { int w = -1; double v = 99; for (int i = 0; i < m.nh; i++) { int x = m.hand[i]; if (!land_(x) && COL[x] & (B | G) && value(m, s, x, true) < v) { v = value(m, s, x, true); w = x; } } if (w >= 0 && v < 5) add(10, mMox, w); } add(P.bfirst ? 8.5 : 6.5, mBauble); }
  if (have(m, mCarpet) && !m.carpet && can(mCarpet) && (isles(s) || !s.turn)) add(7, mCarpet);
  if (!rdy && have(m, mDT) && can(mDT) && left_in(m, mDD)) add(6, mDT);
  if (!rdy && !have(m, mDT) && have(m, mMyst) && can(mMyst) && m.top == 0 && left_in(m, mDD)) add(5.6, mMyst);
  int want_ = -1; if (rdy && (have(m, mMyst) || have(m, mDT))) { double v = 3.9; for (int q : {mVeil, mFoW, mRitual, mBauble, mDaze}) if (left_in(m, q) && (instsorc(q) || have(m, mDT)) && value(m, s, q, false) > v) { v = value(m, s, q, false); want_ = q; } }
  if (want_ >= 0 && have(m, mMyst) && instsorc(want_) && can(mMyst) && !m.top) add(3.2, mMyst); else if (want_ >= 0 && have(m, mDT) && can(mDT)) add(3.1, mDT);
  if (have(m, mPonder) && can(mPonder) && !(m.top && rdy)) add(m.top ? 6.5 : 5, mPonder); if (have(m, mConsider) && can(mConsider)) add(m.top ? 6.4 : 4.6, mConsider); if (have(m, mBS) && can(mBS) && (m.turn > 1 || !rdy) && !(rdy && m.turn < 4)) add(m.top ? 6 : 4, mBS); if (have(m, mScour) && can(mScour) && !rdy && !m.top) add(3, mScour);
  if (have(m, mCruise) && can(mCruise)) add(6.2, mCruise);
  if (m.lurrus == 2) { if (!m.recast) { if (m.gy[mBauble] && !m.bauble && affordable(m, s, {{0, 0}})) add(7.5, mBauble, 100); else if (m.gy[mDRS] && can(mDRS) && m.nd < 2) add(6, mDRS, 100); } if (m.bauble && !m.btap && !m.recast && spare(m, s) >= 2 && (m.bauble > 1 || !rdy)) add(3.5, mBauble, 200); }
  if (m.lurrus == 1 && can(mLurrus)) add(5.5, mLurrus); if (m.lurrus == 0 && spare(m, s) >= 3 && (m.turn >= 3)) add(2.5, mLurrus, 100);
  if (m.bauble == 1 && have(m, mBauble) && spare(m, s) >= 2) add(2, mBauble); if (m.bauble > 1 && spare(m, s) >= 1) add(2.1, mBauble, 200);   /* the second one first, so the shield never drops */
  { int bw = in_play(s, Orcish_Bowmasters); if (bw && (b.c == mPonder || b.c == mConsider || b.c == mBS || b.c == mScour || b.c == mCruise)) { int k = bw * (b.c == mBS || b.c == mCruise ? 3 : 1); if (m.life - k < 5 || (k > 1 && rdy)) return false; } }
  if (b.c < 0) return false;
  int c = b.c; Cost keep; if (have(m, mVeil)) keep.push_back({G, 0}); keep.push_back({0, 0});
  if (c == mMox) { lose(m, mMox); lose(m, b.how); m.storm++; m.mox[m.nm] = COL[b.how]; m.mtap[m.nm++] = 0; SAY("    Chrome Mox, exiling %s\n", NAME[b.how]); return true; }
  if (c == mLurrus && b.how == 100) { pay_up(m, s, {{0, 0}, {0, 0}, {0, 0}}); m.lurrus = 1; SAY("    pay 3 for Lurrus\n"); return true; }
  if (b.how == 200) { pay_up(m, s, {{0, 0}}); m.bauble--; yard(m, mBauble); ST.crack++; SAY("    crack Vexing Bauble\n"); draw1(m, s); return true; }
  Cost k = cost_of(m, c); pay_up(m, s, k, keep); m.storm++; SAY("    %s%s\n", NAME[c], b.how == 100 ? " (from the graveyard with Lurrus)" : "");
  if (b.how == 100) { m.recast = 1; m.gy[c]--; } else if (c == mLurrus) m.lurrus = 3; else lose(m, c);
  if (c == mCruise) { int e = 7; for (int i = 0; i < NMY && e; i++) { int q = (i + mPool) % NMY; if (land_(q)) continue; while (m.gy[q] && e && q != mOracle && q != mScour && q != mUnearth && q != mBauble) { m.gy[q]--; e--; } } for (int i = 0; i < NMY && e; i++) while (m.gy[i] && e) { m.gy[i]--; if (land_(i)) m.gyl--; e--; } }
  if (c == mBauble) ST.baub++;
  double will = c == mBauble ? P.force : c == mLurrus ? std::min(1.0, P.fd + 0.2) : c == mDT ? P.fd : c == mCarpet ? P.fc : 0; bool dazed = c == mBauble || c == mLurrus || c == mDRS || c == mTS || c == mDT || c == mCarpet || c == mCruise; if (dazed && will < 1 && c != mBauble && F01() >= std::max(P.dz, c == mCarpet ? P.fc : 0.0)) dazed = false;
  if (dazed && !fight(s, m, c, keep, 0, will)) { yard(m, c == mLurrus ? mLurrus : c); SAY("      countered\n"); return true; }
  switch (c) {
    case mDRS: m.dsick[m.nd] = 1; m.dtap[m.nd++] = 0; return true; case mBauble: m.bauble++; ST.baubres++; return true; case mCarpet: m.carpet++; carpet_mana(m, s, 1); return true; case mLurrus: m.lurrus = 2; ST.lurr++; return true; }
  if (c == mTS) { m.life -= 2; int w = -1; for (int q : {Force_of_Will, Daze, Force_of_Negation, Flusterstorm, Spell_Pierce, Stifle}) if (in_hand(s, q)) { w = q; break; } if (w < 0) for (int i = 0; i < s.nh; i++) { int q = ID(s.hand[i]); if (!is(q, LAND) && (w < 0 || want(s, q, 1) > want(s, w, 1))) w = q; } if (w >= 0) { SAY("      takes %s\n", F[w].name); they_lose(s, w); } nknown = 0; for (int i = 0; i < s.nh; i++) KNOWN[nknown++] = ID(s.hand[i]); }
  int tg = rdy && want_ >= 0 ? want_ : mDD; if (c == mMyst || c == mDT) SAY("      finds %s\n", NAME[tg]);
  if (c == mDT) { fetch_out(m, tg); mix(m); m.hand[m.nh++] = tg; }
  if (c == mMyst) { fetch_out(m, tg); mix(m); m.lib[m.n++] = tg; m.top = 1; }
  if (c == mPonder) ponder(m, s); if (c == mBS) brainstorm(m, s); if (c == mConsider) { look1(m, s); draw1(m, s); } if (c == mScour) { for (int i = 0; i < 2 && m.n; i++) yard(m, m.lib[--m.n]); draw1(m, s); } if (c == mCruise) for (int i = 0; i < 3; i++) draw1(m, s);
  yard(m, c); return true; }

/* ------------------------------------------------------------------ the deck */
static int LIST[NMY]; static u8 LAY[60];
static void make_list(const char *arm, bool play) {
  static const int MAIN[NMY] = {4, 2, 1, 4, 3, 1, 1, 4, 1, 4, 4, 4, 4, 1, 2, 0, 0, 0, 0, 0, 1, 1, 4, 2, 4, 2, 1, 1, 4, 0}; memcpy(LIST, MAIN, sizeof LIST); char buf[200]; snprintf(buf, sizeof buf, "%s", arm); char *more = strchr(buf, '/'); if (more) *more++ = 0; arm = buf;
  /* Liam's plans. Reanimator and UBx: -3 Ponder, -1 Mox, -1 Brainstorm (play) or Daze (draw), +3 Veil, +2 Carpet. Blink: -3 Ponder, -2 Mox, -2 Mystical, -1 Daze, +3 Veil, +3 Thoughtseize, +2 Carpet.
   * The others are guesses: the same cuts, with 2 Thoughtseize for the Carpets against decks with few Islands. */
  int v = 3, b = 0; bool suited = false, none = false; if (!strcmp(arm, "veil")) v = 3, b = 0; else if (!strcmp(arm, "bauble")) v = 0, b = 3; else if (!strcmp(arm, "bauble2")) v = 0, b = 3, suited = true; else if (!strcmp(arm, "veil2")) suited = true; else if (!strcmp(arm, "split21")) v = 2, b = 1; else if (!strcmp(arm, "split12")) v = 1, b = 2; else if (!strcmp(arm, "none")) v = b = 0, none = true; else { fprintf(stderr, "no arm %s\n", arm); exit(1); }
  LIST[mVeil] = v; LIST[mBauble] = b; auto cut = [&](int c, int k) { LIST[c] -= k; };
  if (deck == 7) { if (suited) cut(mPonder, 1), cut(mMox, 2), cut(mMyst, 2), cut(mDaze, 3); else cut(mPonder, none ? 0 : 3), cut(mMox, 2), cut(mMyst, 2), cut(mDaze, 1); LIST[mTS] = 3; LIST[mCarpet] = 2; }
  else { if (suited) cut(mMox, 2), cut(mDaze, 3); else cut(mPonder, none ? 0 : 3), cut(mMox, 1), cut(play ? mBS : mDaze, 1); if (deck == 2 || deck == 13 || deck == 18 || deck == 20) LIST[mTS] = 2; else LIST[mCarpet] = 2; }
  if (P.game1) memcpy(LIST, MAIN, sizeof LIST);
  for (char *q = more; q && *q;) { int c = strtol(q, &q, 10), k = strtol(q, &q, 10); LIST[c] += k; if (*q == '/') q++; }   /* card number, then how many: /20-1/29+1 */
  int n = 0; for (int i = 0; i < NMY; i++) { if (LIST[i] < 0) { fprintf(stderr, "bad list\n"); exit(1); } n += LIST[i]; } if (n != 60) { fprintf(stderr, "%d cards\n", n); exit(1); }
  int k = 0, need[NMY]; std::vector<int> open_; memcpy(need, LIST, sizeof need); for (int c = 0; c < NMY; c++) for (int i = 0; i < MAIN[c]; i++, k++) if (need[c] > 0) { LAY[k] = c; need[c]--; } else open_.push_back(k);
  size_t o = 0; for (int c = 0; c < NMY; c++) while (need[c]-- > 0) LAY[open_[o++]] = c; }
static bool keep_mine(const Me &m, int size) {
  int l = 0; for (int i = 0; i < m.nh; i++) l += land_(m.hand[i]) && m.hand[i] != mCavern; int can = have(m, mPonder) + have(m, mBS) + have(m, mConsider), tut = have(m, mDT) + have(m, mMyst), dd = have(m, mDD), fast = have(m, mDRS) + have(m, mMox) + have(m, mRitual), prot = have(m, mFoW) + have(m, mVeil) + have(m, mBauble) + have(m, mDaze) + have(m, mTS);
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
    reseed(1); untap_me(m, s); if (t || !you_first) { if (!m.n) return done2(false); draw1(m, s, false); } if (m.carpet) carpet_mana(m, s, m.carpet);
    if (talk) { printf("turn %d (%d life), hand:", m.turn, m.life); for (int i = 0; i < m.nh; i++) printf(" %s,", NAME[m.hand[i]]); printf(" | lands:"); for (int i = 0; i < m.nl; i++) printf(" %s", NAME[m.land[i]]); if (m.nd) printf(" | %d Deathrite", m.nd); if (m.nm) printf(" | %d Mox", m.nm); if (m.bauble) printf(" | Bauble"); if (m.carpet) printf(" | Carpet"); if (m.lurrus) printf(" | Lurrus%s", m.lurrus == 1 ? " in hand" : m.lurrus == 2 ? "" : " gone"); printf("\n"); }
    int nh0 = -1; double alive = -1;
    for (int go = 0; go < 16; go++) {
      had |= have(m, mBauble); SAW |= have(m, P_card) > 0; int sig = m.nh * 100 + (spare(m, s) + m.cp) * 10 + m.landed + have(m, mDD) * 5000; if (sig != nh0) { nh0 = sig; Cfg c; double w = best_way(s, m, c);
        if (w >= 0) { if (alive < 0) alive = survive(s, m); double hold_ = alive * (P.wait - P.late * std::max(0, m.turn - 2)); SAY("   (going now wins %.0f%%. they don't kill you next turn: %.0f%%)\n", 100 * w, 100 * alive);
          if (w >= hold_) { int a = attempt(s, m, c, true); if (m.life <= 0) return done2(false); if (a == 1) { finish(s, m, 8); return done2(win_); } continue; } } }
      if (!setup(s, m)) break; if (m.life <= 0 || deckout) return done2(false); }
    while (m.nh > 7) { int w = least_mine(m, s); lose(m, w); yard(m, w); }
    reseed(2); if (!their_turn(s, m)) return done2(false); }
  r.turn = m.turn; r.res = 0; return r; }

int main(int argc, char **argv) {
  if (argc < 5) { fprintf(stderr, "usage: duel DECK veil|bauble|bauble2|split21|split12|none GAMES SEED [wait=] [late=] [force=] [defend=] [bfirst=] [first=0|1] [watch]\n"); return 1; }
  deck = -1; for (int i = 0; i < NDECKS; i++) if (!strcmp(DECKS[i].name, argv[1])) deck = i; if (deck < 0) { fprintf(stderr, "no deck %s\n", argv[1]); return 1; }
  long N = atol(argv[3]); uint64_t seed = strtoull(argv[4], 0, 10); int only = -1;
  for (int i = 5; i < argc; i++) { char *e = strchr(argv[i], '='); double v = e ? atof(e + 1) : 0; if (!strncmp(argv[i], "wait=", 5)) P.wait = v; else if (!strncmp(argv[i], "late=", 5)) P.late = v; else if (!strncmp(argv[i], "force=", 6)) P.force = v; else if (!strncmp(argv[i], "adapt=", 6)) P.adapt = v; else if (!strncmp(argv[i], "dz=", 3)) P.dz = v; else if (!strncmp(argv[i], "fd=", 3)) P.fd = v; else if (!strncmp(argv[i], "pf=", 3)) P.pf = v; else if (!strncmp(argv[i], "fc=", 3)) P.fc = v; else if (!strncmp(argv[i], "bait=", 5)) P.bait = v; else if (!strncmp(argv[i], "kill=", 5)) P.kill = v; else if (!strncmp(argv[i], "hate=", 5)) P.hate = v; else if (!strncmp(argv[i], "disc=", 5)) P.disc = v; else if (!strncmp(argv[i], "vhold=", 6)) P.vhold = v; else if (!strncmp(argv[i], "bhold=", 6)) P.bhold = v; else if (!strncmp(argv[i], "sea=", 4)) P.sea = v; else if (!strncmp(argv[i], "swamp=", 6)) P.swamp = v; else if (!strncmp(argv[i], "game1=", 6)) P.game1 = v; else if (!strcmp(argv[i], "bits")) bits_ = true;
    else if (!strncmp(argv[i], "cblank=", 7)) P.cblank = v; else if (!strncmp(argv[i], "blank=", 6)) P.blank = v; else if (!strncmp(argv[i], "gland=", 6)) P.gland = v; else if (!strncmp(argv[i], "vval=", 5)) P.vval = v; else if (!strncmp(argv[i], "gwhen=", 6)) P.gwhen = v; else if (!strncmp(argv[i], "lurrus=", 7)) P.lurrus = v; else if (!strncmp(argv[i], "anyveil=", 8)) P.anyveil = v; else if (!strncmp(argv[i], "defend=", 7)) P.defend = v; else if (!strncmp(argv[i], "bfirst=", 7)) P.bfirst = v; else if (!strncmp(argv[i], "first=", 6)) only = v; else if (!strcmp(argv[i], "watch")) talk = true; }
  rs[0] = 88172645463325252ull; rs[1] = 1; values(); mark_hurts(); post = !P.game1; pick_deck();
  static const struct { int deck, card, n; } MORE[] = {{6, Abrade, 1}, {6, Meltdown, 1}, {6, Treasure_Cruise, -2}, {15, Abrade, 3}, {15, Lightning_Bolt, -2}, {15, Treasure_Cruise, -1}, {13, Shattering_Spree, 2}, {13, Tormods_Crypt, -2}, {7, Prismatic_Ending, 2}, {7, Phelia_Exuberant_Shepherd, -2}, {2, Into_the_Flood_Maw, 2}, {2, Stock_Up, -2}, {20, Engineered_Explosives, 3}, {20, Harbinger_of_the_Seas, -3}};
  if (P.hate) for (auto &x : MORE) if (x.deck == deck) COPIES[x.card] += x.n; for (auto &t : TUNED) if (t.deck == deck) V[t.card] = t.v; digs = true;
  P_card = !strncmp(argv[2], "bauble", 6) ? mBauble : !strcmp(argv[2], "none") ? mPonder : mVeil; if (getenv("CARD")) P_card = atoi(getenv("CARD"));
  for (int yf = 0; yf < 2; yf++) { if (only >= 0 && only != yf) continue; make_list(argv[2], yf); memset(&ST, 0, sizeof ST); memset(OPEN, 0, sizeof OPEN); memset(AU, 0, sizeof AU); memset(STOP_, 0, sizeof STOP_); std::string bt, us; long w = 0, un = 0, res = 0, tr = 0, tt = 0; long byt[16] = {0};
    for (long g = 0; g < N; g++) { gseed = seed * 1000003 + g + yf * 500009ull; gturn = 0; dream[0] = gseed ^ 0xA5A5F00Dull; dream[1] = gseed * 31 + 7; reseed(0); if (talk) printf("\n=== game %ld, you're on the %s\n", g + 1, yf ? "play" : "draw"); Res r = game(yf); w += r.win; if (bits_) { char c = HOW == '?' ? 'a' : HOW; bt += SAW ? c - 32 : c; us += USED ? '1' : '0'; } OPEN[opened][0]++; OPEN[opened][1] += r.win; un += !r.over; res += r.res; tr += r.tries; if (r.win) tt += r.turn, byt[std::min(15, r.turn)]++; if (talk) printf(r.win ? "YOU WIN\n" : r.over ? "YOU LOSE\n" : "UNFINISHED\n"); }
    printf("%s,%s,%s,%ld,%.4f,%.4f,%.4f,%.3f,%.2f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%ld,%ld,%ld,%ld\n", argv[1], argv[2], yf ? "play" : "draw", N, (double)w / N, (double)un / N, (double)res / N, (double)tr / N, w ? (double)tt / w : 0, (double)ST.baub / N, (double)ST.baubres / N, (double)ST.veil / N, (double)ST.crack / N, (double)ST.lurr / N, (double)ST.had / N, (double)ST.stuck / N, OPEN[1][0], OPEN[1][1], OPEN[0][0], OPEN[0][1]); if (bits_) printf("BITS,%s,%s,%s,%llu,%s,%s\n", argv[1], argv[2], yf ? "play" : "draw", (unsigned long long)seed, bt.c_str(), us.c_str()); if (getenv("AUD")) for (int a = 0; a < NA; a++) printf("AUD,%s,%s,%d,%s,%ld\n", argv[1], argv[2], a, ANAME[a], AU[a]); if (getenv("AUD")) for (int a = 0; a < NCARDS; a++) if (STOP_[a]) printf("STOP,%s,%s,%s,%ld\n", argv[1], argv[2], F[a].name, STOP_[a]); if (getenv("UP") && yf) for (int a = 0; a < 4; a++) for (int b = 0; b < 3; b++) if (UP_[a][b][0]) printf("UP,%s,%d,%ld,%ld\n", (const char *[]){"nothing", "Veil without the mana", "Veil ready", "Bauble out"}[a], b, UP_[a][b][0], UP_[a][b][1]); fflush(stdout); }
}
