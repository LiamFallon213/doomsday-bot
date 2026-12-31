/* How fast does each Timeless deck kill a Doomsday player, and what is it holding? Plays the real lists (decks.h, from
 * metagame.py) against someone who doesn't interact, and saves the full spread of damage, so any life total can be read later.
 *
 *   clang++ -O3 -march=native -o clock clock.cpp
 *   ./clock "UBx Tempo" games  100000 1 > ubx_games.csv       whole games
 *   ./clock "UBx Tempo" boards  20000 2 > ubx_boards.csv      set boards
 *   ./clock "UBx Tempo" cards  200000 3 > ubx_cards.csv       which cards they have for you
 *   ./clock "UBx Tempo" open  200000 4 > ubx_open.csv         how often they have mana left for removal
 *   ./clock "UBx Tempo" early 20000 5                         how often they've done 0, 1, 2, ... damage by the time you cast Doomsday
 *   ./clock "UBx Tempo" scour 100000 6 > ubx_scour.csv        how much two more cards in their graveyard help them
 *   ./clock "UBx Tempo" watch 5 7                             print 5 games turn by turn
 * Add "g1" or "post" at the end for just the game 1 or the post-board games. Post-board also saves how many cards they kept.
 *
 * Each turn they pick the set of plays that's worth the most (val() below), casting whatever draws cards first and choosing
 * again after each. Each turn it also works out the most damage they could do by going all in. Damage is counted from when
 * Doomsday resolves. Counterspells and removal stay in hand. */
#include <algorithm>
#include <cctype>
#include <iterator>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
#include "decks.h"

typedef uint8_t u8;
typedef uint16_t u16;
enum { LAND = 1, CREATURE = 2, ARTIFACT = 4, ENCHANTMENT = 8, WALKER = 16, INSTANT = 32, SORCERY = 64, KINDRED = 128 };
enum { FLY = 1, HASTE = 2, DOUBLE = 4, LEGEND = 8, ELDRAZI = 16, FETCH = 32, SHOCK = 64, TAPPED = 128, MDFC = 256, HUMAN = 512 };
enum { W = 1, U = 2, B = 4, R = 8, G = 16, C = 32, ANY = 63 };
enum { NEW = 1024 };                                        /* Hydroponics Architect made this land an Island that draws a card */
enum { MAXT = 4, MAXD = 25, DEAD = 60 };
enum { NORMAL = 0, ALT = 1 };                               /* ALT: dash, warp, evoke or cycling. Other numbers mean a choice (X, or what to find) */
enum Kind : u8 { K_LAND, K_TOMB, K_FLOAT, K_ROCK, K_TREASURE, K_DORK, K_EXTRA, K_SHAMAN, K_SPAWN };
enum { FOR_CREATURES = 1, FOR_ELDRAZI = 2, FOR_LEGENDS = 4 };
struct Src { u8 mask, kind, res; };
struct Perm { u16 c; int8_t n, tmp; u8 sick, tap, x; };     /* n: counters. tmp: until end of turn. x: what it's marked with */
struct Opt { u16 c, m; };                                   /* a card and how to play it */
struct S {
  u16 lib[66]; int top, n;                                  /* the library is lib[top..n) */
  u16 hand[24]; int nh;
  u16 land[24]; int nl;
  Perm p[44]; int np;
  u16 gy[64]; int ngy;
  Src m[28]; int nm;                                        /* mana still open this turn */
  int kept, found;                                          /* post-board: the cards they kept, and whether they had what they were looking for */
  int life, cum, dd, turn, energy, storm, revolt, drops, came, draws, bauble, boon, piled, spells, disc, stripped, tapped, cast_any, gained, walker, exile[2];                      /* exile: warped Riddlers and Emissaries, castable for full price */
};

static uint64_t rs[2];
static inline uint64_t rnd64() { uint64_t a = rs[0], b = rs[1]; rs[0] = b; a ^= a << 23; rs[1] = a ^ b ^ (a >> 17) ^ (b >> 26); return rs[1] + b; }
static inline int rnd(int n) { return (int)(((rnd64() >> 32) * (uint64_t)n) >> 32); }
static int noshow = 99;                                      /* from this turn on, Show and Tell is a dead card for them (the show job) */
static bool only_post = false, only_g1 = false;             /* run just the post-board games, or just game 1 */
static int deck = 0, post = 0, hold = 0, answered = 0, early = 0, trace = 0;
static int looks = 0;                                        /* what they mulligan for post-board. 0: nothing. 1: a free counterspell. 2: hate */
static bool is_hate(int c), counters(const S &s);
static void see_you_coming();
static bool digs = false;                                   /* counting cards, for a deck with counterspells: once Doomsday has resolved, they look for one first */
static bool nodraw = false;                                 /* working out the most damage: cards they'd draw are unknown */
static double V[NCARDS];                                    /* how much they want to play each card */
static int PRIO[NCARDS];                                    /* what goes first */
static int HOLD = 0;                                        /* the removal spell they keep a mana up for, when hold is on */
#define ID(c) ((c) & 1023)
static inline bool is(int c, int t) { return F[ID(c)].types & t; }
static inline bool flag(int c, int f) { return F[ID(c)].flags & f; }
static inline bool colorless(int c) { return !(F[c].color & 95) && !is(c, LAND); }

/* ------------------------------------------------------------------------------------------ counting */
static int in_hand(const S &s, int c) { int k = 0; for (int i = 0; i < s.nh; i++) k += ID(s.hand[i]) == c; return k; }
static int in_play(const S &s, int c) { int k = 0; for (int i = 0; i < s.np; i++) k += s.p[i].c == c; return k; }
static int in_yard(const S &s, int c) { int k = 0; for (int i = 0; i < s.ngy; i++) k += ID(s.gy[i]) == c; return k; }
static int in_lands(const S &s, int c) { int k = 0; for (int i = 0; i < s.nl; i++) k += ID(s.land[i]) == c; return k; }
static int at(const S &s, int c) { for (int i = 0; i < s.np; i++) if (s.p[i].c == c) return i; return -1; }
static int find(const S &s, int c) { for (int i = s.top; i < s.n; i++) if (ID(s.lib[i]) == c) return i; return -1; }
static int creatures(const S &s) { int k = 0; for (int i = 0; i < s.np; i++) k += is(s.p[i].c, CREATURE); return k; }
static int artifacts(const S &s) { int k = 0; for (int i = 0; i < s.np; i++) k += is(s.p[i].c, ARTIFACT); for (int i = 0; i < s.nl; i++) { int c = ID(s.land[i]); k += c == Great_Furnace || c == Seat_of_the_Synod || c == Vault_of_Whispers; } return k; }
static int eldrazi(const S &s) { int k = 0; for (int i = 0; i < s.np; i++) k += is(s.p[i].c, CREATURE) && flag(s.p[i].c, ELDRAZI); return k; }
static int lands(const S &s) { return s.nl + in_play(s, T_Bent_Land); }
static int types(const S &s) { int t = 0; for (int i = 0; i < s.ngy; i++) t |= F[ID(s.gy[i])].types; return t; }
static int yours(const S &s) { return s.dd ? (s.dd > 1 ? SORCERY | INSTANT : SORCERY) : s.turn > 1 ? LAND | INSTANT | SORCERY : INSTANT; }   /* card types in your graveyard */
static int bits(int m) { return __builtin_popcount(m); }
static int spell_in_yard(const S &s) { int k = s.dd ? 1 : 0; for (int i = 0; i < s.ngy; i++) k += is(s.gy[i], INSTANT | SORCERY); return k; }
static int land_in_yard(const S &s) { for (int i = s.ngy; i--;) if (is(s.gy[i], LAND)) return i; return -1; }
static bool ready(const Perm &p) { return is(p.c, CREATURE) && !p.sick && !p.tap; }
static int echoes(const S &s) { return 1 + in_play(s, Echoes_of_Eternity); }

static int power(const S &s, int i) {
  const Perm &p = s.p[i]; int c = p.c, x = F[c].pow + p.n + p.tmp;
  switch (c) {
    case Nethergoyf: x += bits(types(s)); break;
    case Barrowgoyf: case Pyrogoyf: x += bits(types(s) | yours(s)); break;
    case Dragons_Rage_Channeler: if (bits(types(s)) >= 4) x += 2; break;
    case Krang_Master_Mind: x += artifacts(s) - 1; break;
  }
  if (is(c, CREATURE) && colorless(c)) x += in_play(s, It_That_Heralds_the_End) - (c == It_That_Heralds_the_End);
  return x < 0 ? 0 : x;
}

/* ------------------------------------------------------------------------------------------ moving cards */
static void drop(S &s, int i) { s.hand[i] = s.hand[--s.nh]; }
static int warp(int c) { return c == Quantum_Riddler ? 0 : c == Pinnacle_Emissary ? 1 : -1; }
static void take(S &s, int c) { for (int i = 0; i < s.nh; i++) if (ID(s.hand[i]) == c) { drop(s, i); return; } }
static void shuffle(S &s) { for (int i = s.n - 1; i > s.top; i--) std::swap(s.lib[i], s.lib[s.top + rnd(i - s.top + 1)]); }
static int pull(S &s, int i) { int c = s.lib[i]; s.lib[i] = s.lib[--s.n]; shuffle(s); return c; }   /* search the library for it */
static void to_bottom(S &s, int c) { if (s.n >= 66) { memmove(s.lib, s.lib + s.top, (s.n - s.top) * sizeof(u16)); s.n -= s.top; s.top = 0; } s.lib[s.n++] = c; }
static void bury(S &s, int c) {
  if (ID(c) == Emrakul_the_Aeons_Torn) { to_bottom(s, c); return; }
  if (s.ngy < 64) s.gy[s.ngy++] = c;
  if (!is(c, INSTANT | SORCERY)) for (int i = 0; i < s.np; i++) if (s.p[i].c == Moonshadow && s.p[i].n < 0) s.p[i].n++;
}
static void unbury(S &s, int i) { s.gy[i] = s.gy[--s.ngy]; }
static void left(S &s) { s.revolt = 1; int i = at(s, Super_Shredder); if (i >= 0) s.p[i].n++; }     /* a permanent left the battlefield */
static void enter(S &s, int c, int how = 0);
static void gone(S &s, int i, bool dies = true) {
  int c = s.p[i].c; s.p[i] = s.p[--s.np]; left(s);
  if (c == T_Munitions) s.cum += 2;
  if (dies && c < T_Spawn) bury(s, c);
}
static void drawn(S &s, int c) { if (s.nh < 24) s.hand[s.nh++] = c; s.draws++; }
static void draw(S &s, int k = 1) { while (k-- > 0) { if (nodraw || s.top >= s.n) return; drawn(s, s.lib[s.top++]); } }

/* ------------------------------------------------------------------------------------------ mana */
struct Pip { u8 mask, res, who; };
static int res_of(int c) { return (is(c, CREATURE) ? FOR_CREATURES : 0) | (flag(c, ELDRAZI) && colorless(c) ? FOR_ELDRAZI : 0) | (flag(c, LEGEND) ? FOR_LEGENDS : 0); }
static int usable(const Src &m, const Pip &p) {
  int k = m.mask;
  if (m.res & FOR_ELDRAZI && !(p.res & FOR_ELDRAZI)) return 0;
  if (m.res & FOR_CREATURES && !(p.res & FOR_CREATURES)) k &= C;
  if (m.res & FOR_LEGENDS && !(p.res & FOR_LEGENDS)) k &= C;
  return p.mask ? k & p.mask : k;
}
/* Give every pip a source, colored ones first and the plainest sources first. use[] says which. */
static bool assign(const Src *m, int nm, const Pip *p, int np, int i, uint32_t used, u8 *use) {
  if (i == np) return true;
  int seen = -1;
  for (int k = 0; k < nm; k++) if (!(used >> k & 1) && usable(m[k], p[i])) {
    int key = m[k].mask | m[k].kind << 8 | m[k].res << 12; if (key == seen) continue; seen = key;
    use[i] = k; if (assign(m, nm, p, np, i + 1, used | 1u << k, use)) return true;
  }
  return false;
}
static bool payable(const Src *m, int nm, const Pip *p, int np, u8 *use) {
  if (np > nm) return false;
  Pip q[24]; int at[24], k = 0; for (int pass = 0; pass < 2; pass++) for (int i = 0; i < np; i++) if ((p[i].mask != 0) == !pass) { q[k] = p[i]; at[k++] = i; }
  u8 u[24]; if (!assign(m, nm, q, np, 0, 0, u)) return false;
  for (int i = 0; i < np; i++) use[at[i]] = u[i];
  return true;
}
static void order(S &s) { std::sort(s.m, s.m + s.nm, [](const Src &a, const Src &b) { int x = (a.kind > K_TREASURE ? a.kind * 100 : a.kind == K_TREASURE ? 90 : 0) + bits(a.mask) - (a.res ? 2 : 0), y = (b.kind > K_TREASURE ? b.kind * 100 : b.kind == K_TREASURE ? 90 : 0) + bits(b.mask) - (b.res ? 2 : 0); return x < y || (x == y && (a.mask < b.mask || (a.mask == b.mask && (a.kind < b.kind || (a.kind == b.kind && a.res < b.res))))); }); }
static void float_mana(S &s, int mask, int kind, int res = 0) { if (s.nm < 28) s.m[s.nm++] = {(u8)mask, (u8)kind, (u8)res}; }
static int moon(const S &s) { return in_play(s, Blood_Moon) + in_play(s, Magus_of_the_Moon); }
static void tap_land(S &s, int card) {                       /* the mana one untapped land gives */
  int c = ID(card), k = F[c].mask, extra = (in_lands(s, Yavimaya_Cradle_of_Growth) ? G : 0) | (in_lands(s, Urborg_Tomb_of_Yawgmoth) ? B : 0) | (card & NEW ? U : 0);
  if (moon(s) && !(c == Mountain || c == Island || c == Swamp || c == Plains || c == Forest)) { float_mana(s, R, K_LAND); return; }
  if (c == Ancient_Tomb) { if (s.life > 3) { float_mana(s, C, K_TOMB); float_mana(s, C, K_TOMB); } else if (extra) float_mana(s, extra, K_LAND); return; }
  if (c == Eldrazi_Temple) { float_mana(s, C | extra, K_LAND); float_mana(s, C, K_LAND, FOR_ELDRAZI); return; }
  if (c == Cavern_of_Souls || c == Echoing_Cavern) { if (extra) float_mana(s, C | extra, K_LAND); else float_mana(s, ANY, K_LAND, FOR_CREATURES); return; }
  k |= extra; if (k) float_mana(s, k, K_LAND);
}
static void untap_mana(S &s) {                               /* everything that can make mana at the start of a turn */
  s.nm = 0; for (int i = 0; i < s.nl; i++) tap_land(s, s.land[i]);
  int yl = 0, cubs = in_play(s, Badgermole_Cub); for (int i = 0; i < s.ngy; i++) yl += is(s.gy[i], LAND);
  if (!s.dd && s.turn > 0) yl++;                              /* a fetch of yours */
  for (int i = 0; i < s.np; i++) { Perm &p = s.p[i]; int c = p.c;
    if (c == Chrome_Mox && p.x) float_mana(s, p.x, K_ROCK);
    if (c == Firdoch_Core) float_mana(s, ANY, K_ROCK);
    if (c == Mox_Opal && artifacts(s) >= 3) float_mana(s, ANY, K_ROCK);
    if (c == Mox_Jasper && (in_play(s, Firdoch_Core) || in_play(s, Faceless_Agent))) float_mana(s, ANY, K_ROCK);   /* changelings are Dragons */
    if (c == T_Treasure) float_mana(s, ANY, K_TREASURE);
    if (c == T_Spawn) float_mana(s, C, K_SPAWN);
    if (ready(p)) {
      bool dork = false;
      if (c == Deathrite_Shaman && yl > 0) { yl--; float_mana(s, ANY - C, K_SHAMAN); dork = true; }
      if (c == Delighted_Halfling) { float_mana(s, ANY, K_DORK, FOR_LEGENDS); dork = true; }
      if (c == T_Bent_Land) { float_mana(s, p.x, K_DORK); dork = true; }
      if (dork) for (int j = 0; j < cubs; j++) float_mana(s, G, K_EXTRA); } }
  order(s);
}
static void spend(S &s, uint32_t used) {
  int dorks = 0, extra = 0, tomb = 0, k = 0; Src keep[28];
  auto tap = [&](int c) { for (int i = 0; i < s.np; i++) if (s.p[i].c == c && ready(s.p[i])) { s.p[i].tap = 1; return true; } return false; };
  for (int i = 0; i < s.nm; i++) { if (!(used >> i & 1)) { keep[k++] = s.m[i]; continue; }
    switch (s.m[i].kind) {
      case K_TOMB: tomb++; break;
      case K_TREASURE: { int j = at(s, T_Treasure); if (j >= 0) gone(s, j); break; }
      case K_SPAWN: { int j = at(s, T_Spawn); if (j >= 0) gone(s, j); break; }
      case K_SHAMAN: { tap(Deathrite_Shaman); int j = land_in_yard(s); if (j >= 0) unbury(s, j); dorks++; break; }
      case K_DORK: if (!tap(s.m[i].res ? Delighted_Halfling : T_Bent_Land)) tap(Delighted_Halfling); dorks++; break;
      case K_EXTRA: extra++; break; } }
  int cubs = in_play(s, Badgermole_Cub);
  while (cubs && extra > dorks * cubs) { bool did = tap(T_Bent_Land) || tap(Delighted_Halfling) || tap(Deathrite_Shaman); dorks++; if (!did) break; }
  s.life -= (tomb + 1) / 2 * 2; memcpy(s.m, keep, sizeof(Src) * k); s.nm = k;
}
static bool pay_for(S &s, int mask, int generic, int res = 0) {   /* an ability */
  Pip p[12]; int np = 0; if (mask) p[np++] = {(u8)mask, (u8)res, 0}; for (int i = 0; i < generic; i++) p[np++] = {0, (u8)res, 0};
  u8 use[24]; if (!payable(s.m, s.nm, p, np, use)) return false;
  uint32_t u = 0; for (int i = 0; i < np; i++) u |= 1u << use[i]; spend(s, u); return true;
}

/* What a card costs now, or -1 */
static int cost(const S &s, Opt o, Pip *p, int who) {
  const Fact &f = F[o.c]; int g = f.generic, res = res_of(o.c), np = 0; bool alt = o.m == ALT;
  auto pip = [&](int m) { p[np++] = {(u8)m, (u8)res, (u8)who}; };
  switch (o.c) {
    case Ragavan_Nimble_Pilferer: if (alt) { pip(R); pip(0); return np; } break;
    case Quantum_Riddler: if (alt) { pip(U); pip(0); return np; } break;
    case Pinnacle_Emissary: if (alt) { pip(U | R); return np; } break;
    case Grief: if (alt) return 0; break;
    case Troll_of_Khazad_dum: if (alt) { pip(0); return np; } break;
    case Chalice_of_the_Void: g = 2; break;
    case Treasure_Cruise: g = std::max(0, 7 - s.ngy); break;
    case Kozileks_Command: g = o.m; break;
    case Green_Suns_Zenith: g = o.m; break;
    case Kappa_Cannoneer: { int k = 0; for (int i = 0; i < s.np; i++) k += is(s.p[i].c, ARTIFACT) && !s.p[i].tap && s.p[i].c != Mox_Opal && !(s.p[i].c == Chrome_Mox && s.p[i].x) && !(ready(s.p[i]) && power(s, i) > 0); g = std::max(0, 5 - k); break; }
    case Krang_Master_Mind: g = std::max(0, 6 - artifacts(s)); break;
    case The_Wandering_Rescuer: { int k = 0, w = f.np; for (int i = 0; i < s.np; i++) k += is(s.p[i].c, CREATURE) && s.p[i].sick; g -= k; if (g < 0) { w = std::max(0, w + g); g = 0; } for (int i = 0; i < w; i++) pip(W); for (int i = 0; i < g; i++) pip(0); return np; }
    case Once_Upon_a_Time: if (!s.cast_any) return 0; break;
    case Force_of_Will: case Daze: return -1;
  }
  if (res & FOR_ELDRAZI) { if (in_lands(s, Eye_of_Ugin)) g -= 2; }
  if (colorless(o.c) && f.mv >= 7) g -= in_play(s, It_That_Heralds_the_End);
  for (int i = 0; i < f.np; i++) pip(f.pip[i]);
  for (int i = 0; i < g; i++) pip(0);
  return np;
}

/* ------------------------------------------------------------------------------------------ what they want */
static int needs_land(const S &s, int self) { int l = lands(s) - self; for (int i = 0; i < s.nh; i++) l += is(s.hand[i], LAND) || flag(s.hand[i], MDFC); return l; }
static bool black_card(int c) { return F[ID(c)].color & B; }
static int fat(const S &s) { int best = -1; for (int i = 0; i < s.ngy; i++) { int c = ID(s.gy[i]); if (is(c, CREATURE) && F[c].mv < s.life && (best < 0 || V[c] > V[best])) best = c; } return best; }
static bool combo(const S &s, int a, int b) { return (in_hand(s, a) || in_play(s, a)) && (in_hand(s, b) || in_play(s, b)); }

/* How much they want a card in hand. self: it's already there. */
static double want(const S &s, int card, int self) {
  int c = ID(card), o = in_hand(s, c) - self; const Fact &f = F[c]; const bool dd = s.dd || looks == 1;   /* counterspells are worth more once they know */
  if (is(c, LAND)) {
    int l = needs_land(s, self); double v = l < 1 ? 9 : l < 2 ? 7 : l < 3 ? 4.5 : l < 4 ? 2.5 : 1;
    if (c == Strip_Mine) v *= 0.45; if (c == Ancient_Tomb && !in_lands(s, c)) v += 1.5;
    if (c == Dark_Depths) v = in_lands(s, c) || o ? 0.2 : in_lands(s, Thespians_Stage) || in_hand(s, Thespians_Stage) ? 9 : 4.5;
    if (c == Thespians_Stage) v = in_lands(s, c) || o ? 1 : in_lands(s, Dark_Depths) || in_hand(s, Dark_Depths) ? 9 : 4.5;
    if ((c == Eldrazi_Temple || c == Eye_of_Ugin) && !(c == Eye_of_Ugin && (in_lands(s, c) || o))) v += 1.5;
    return v + (card & NEW ? 1.2 : 0); }
  double v = 1 + V[c] + (looks && is_hate(c) ? 1.5 : 0), late = f.mv > lands(s) + 2 ? 0.7 : 1; bool have = in_play(s, c);
  switch (c) {
    case Force_of_Will: return dd ? (o ? 2 : 5) : (o ? 1.5 : 3.4);
    case Force_of_Negation: return dd ? (o ? 2 : 4.6) : 2.4;
    case Daze: return dd ? (o ? 1.5 : 3) : 2.2 - 0.5 * o;
    case Stern_Scolding: return (dd ? 5 : 2) - 1.5 * o;
    case Spell_Pierce: case Flusterstorm: return dd ? 4 : 2;
    case Fatal_Push: case Swords_to_Plowshares: case Stifle: return (dd ? 2.2 : 1.8) - 0.6 * o;
    case Reanimate: return (fat(s) >= 0 && V[fat(s)] > 3) || in_hand(s, Entomb) || (in_hand(s, Grief) && deck != 1) || in_hand(s, Troll_of_Khazad_dum) ? 9 - 3 * o : 5.5 - 3 * o;
    case Entomb: return at(s, Atraxa_Grand_Unifier) >= 0 || in_yard(s, Atraxa_Grand_Unifier) ? 0.2 : in_hand(s, Reanimate) ? 9 - 6 * o : 5 - 3 * o;
    case Show_and_Tell: return o || in_play(s, Omniscience) ? 1.5 : in_hand(s, Emrakul_the_Aeons_Torn) || in_hand(s, Atraxa_Grand_Unifier) || in_hand(s, Omniscience) ? 9 : 6;
    case Sneak_Attack: return o || have ? 0.5 : in_hand(s, Emrakul_the_Aeons_Torn) || in_hand(s, Atraxa_Grand_Unifier) ? 6.5 : 5;
    case Emrakul_the_Aeons_Torn: return o ? 1.2 : in_play(s, Sneak_Attack) || in_play(s, Omniscience) || in_hand(s, Show_and_Tell) || in_hand(s, Sneak_Attack) ? 9 : 5.5;
    case Atraxa_Grand_Unifier: if (deck == 1) return 0; if (deck == 2) return in_hand(s, Emrakul_the_Aeons_Torn) || o ? 1.5 : in_play(s, Sneak_Attack) || in_hand(s, Show_and_Tell) || in_hand(s, Sneak_Attack) ? 7 : 4; return 0.5;
    case Omniscience: return in_hand(s, Show_and_Tell) && in_hand(s, Emrakul_the_Aeons_Torn) ? 6 : 1;
    case Mystical_Tutor: return deck == 1 ? ((in_hand(s, Reanimate) > 0) != (in_hand(s, Entomb) > 0 || fat(s) >= 0) ? 5 : 2) : 3.5 - 2 * o;
    case Natural_Order: return creatures(s) + in_hand(s, Badgermole_Cub) + in_hand(s, Delighted_Halfling) + in_hand(s, Deathrite_Shaman) > 0 ? 8 - 5 * o : 5;
    case Craterhoof_Behemoth: return 0.1;
    case Lightning_Greaves: return o || have ? 0.3 : in_play(s, Nadu_Winged_Wisdom) || in_hand(s, Nadu_Winged_Wisdom) ? 7 : 2;
    case Nadu_Winged_Wisdom: return o || have ? 1 : in_play(s, Lightning_Greaves) || in_hand(s, Lightning_Greaves) ? 8 : 5;
    case Ghost_Lantern: return o || have ? 0.5 : in_play(s, Basking_Broodscale) || in_hand(s, Basking_Broodscale) ? 9 : 4;
    case Basking_Broodscale: return o || have ? 1.5 : in_play(s, Ghost_Lantern) || in_hand(s, Ghost_Lantern) ? 9 : 5;
    case Brain_Freeze: return o ? 1 : s.dd ? 9 : 5;
    case Doomsday: return o ? 1 : 8;
    case Dark_Ritual: return deck == 14 ? (o ? 3 : 6) : 3 - o;
    case Demonic_Tutor: return 6;
  }
  if (flag(c, LEGEND) && (o || have)) v *= 0.35;
  if (flag(c, MDFC)) { int l = needs_land(s, self); if (l < 3) v = std::max(v, l < 1 ? 8.5 : l < 2 ? 6.5 : 4.0); }
  return v * late - 0.25 * o;
}
static int worst(const S &s) { int w = 0; double v = 99; for (int i = 0; i < s.nh; i++) { double x = want(s, s.hand[i], 1); if (x < v) { v = x; w = i; } } return w; }
static int best_of(const S &s, int k) { int b = -1; double v = -1; for (int i = s.top; i < s.n && i < s.top + k; i++) { double x = want(s, s.lib[i], 0); if (x > v) { v = x; b = i; } } return b; }
static int best_where(const S &s, bool (*ok)(int)) { int b = -1; double v = -1; for (int i = s.top; i < s.n; i++) if (ok(ID(s.lib[i]))) { double x = want(s, s.lib[i], 0); if (x > v) { v = x; b = i; } } return b; }
static void surveil(S &s) { if (nodraw || s.top >= s.n) return; int c = s.lib[s.top]; bool fill = in_play(s, Dragons_Rage_Channeler) || in_play(s, Nethergoyf) || in_play(s, Moonshadow) || in_play(s, Barrowgoyf);
  double w = want(s, c, 0); if (w < (fill && !(types(s) & F[ID(c)].types) ? 5.0 : 2.6)) { s.top++; bury(s, c); } }
static void put_back(S &s) { int w = worst(s); u16 c = s.hand[w]; drop(s, w); s.lib[--s.top] = c; }

/* ------------------------------------------------------------------------------------------ lands */
static double land_value(const S &s, int card) {
  int c = ID(card), m = F[c].mask | (card & NEW ? U : 0), have = 0; for (int i = 0; i < s.nl; i++) have |= F[ID(s.land[i])].mask | (s.land[i] & NEW ? U : 0);
  if (c == Cavern_of_Souls || c == Echoing_Cavern) m = ANY;
  double v = 1, need[6] = {0};
  for (int i = 0; i < s.nh; i++) { const Fact &f = F[ID(s.hand[i])]; if (f.types & LAND) continue; for (int b = 0; b < 6; b++) { bool n = false; for (int k = 0; k < f.np; k++) n |= f.pip[k] >> b & 1 && !(f.pip[k] & have & ~(1 << b)); need[b] += n; } }
  for (int b = 0; b < 6; b++) if (m >> b & 1 && need[b] > 0 && !(have >> b & 1)) v += 1.6 + 0.35 * need[b];
  if (F[c].flags & TAPPED && !(F[c].flags & SHOCK)) v -= s.nl >= 3 ? 0.3 : 1.2;
  if (F[c].flags & SHOCK) v -= 0.2;
  switch (c) { case Ancient_Tomb: v += s.nl < 3 ? 2.2 : 1; break; case Strip_Mine: v -= 0.8; break; case Eldrazi_Temple: v += 2; break;
    case Eye_of_Ugin: { if (in_lands(s, c)) return -5; int e = 0; for (int i = 0; i < s.nh; i++) e += flag(s.hand[i], ELDRAZI) && colorless(ID(s.hand[i])) && is(s.hand[i], CREATURE | KINDRED); v += e >= 2 ? 2.6 : e ? 1.2 : -1; break; }
    case Dark_Depths: v = in_lands(s, c) ? -5 : in_lands(s, Thespians_Stage) ? (s.nl >= 3 ? 9 : 3) : s.nl >= 2 ? 1.5 : -0.5; break;
    case Thespians_Stage: if (!in_lands(s, c)) v += in_lands(s, Dark_Depths) ? 5 : 0.8; break;
    case Library_of_Alexandria: if (s.nh >= 7) v += 1.5; else v -= 0.3; break;
    case Gemstone_Caverns: v -= 0.4; break;
    case Yavimaya_Cradle_of_Growth: case Urborg_Tomb_of_Yawgmoth: if (in_lands(s, c)) return -5; break;
    case Seat_of_the_Synod: case Great_Furnace: case Vault_of_Whispers: v += 0.5; break;
    case Petrified_Hamlet: v -= 0.3; break; }
  if (card & NEW) v += 1.5;
  return v;
}
static int reach(const S &s, int mask, double *val) {        /* the best land a fetch can find */
  int b = -1; double bv = -9; for (int i = s.top; i < s.n; i++) { int c = s.lib[i]; if (!is(c, LAND)) continue; int k = F[ID(c)].kinds | (c & NEW ? U : 0); if (!(k & mask)) continue; double v = land_value(s, c); if (v > bv) { bv = v; b = i; } }
  *val = bv; return b; }
static void landfall(S &s) {
  for (int k = in_play(s, Icetill_Explorer); k--;) if (!nodraw && s.top < s.n) bury(s, s.lib[s.top++]);
  if (in_play(s, Bristly_Bill_Spine_Sower)) { int b = -1; for (int i = 0; i < s.np; i++) if (is(s.p[i].c, CREATURE) && (b < 0 || power(s, i) > power(s, b))) b = i; if (b >= 0) s.p[b].n++; }
  if (in_play(s, Springheart_Nantuko)) enter(s, T_Insect);
  if (in_lands(s, Field_of_the_Dead)) { int d = 0; for (int i = 0; i < s.nl; i++) { bool first = true; for (int j = 0; j < i; j++) first &= ID(s.land[j]) != ID(s.land[i]); d += first; } if (d >= 7) enter(s, T_Zombie); }
}
static void enter_land(S &s, int card, bool tapped = false) {
  int c = ID(card); if (s.nl >= 24) return;
  if (F[c].flags & LEGEND && in_lands(s, c)) { bury(s, card); return; }
  if (F[c].flags & SHOCK) { if (s.life > 4) s.life -= 2; else tapped = true; } else if (F[c].flags & TAPPED) tapped = true;
  if ((c == Spirebluff_Canal || c == Darkslick_Shores) && s.nl > 2) tapped = true;
  if (F[c].types & ~LAND) {}                                  /* artifact lands count through artifacts() */
  s.land[s.nl++] = card;
  if (tapped) s.tapped++; else { tap_land(s, card); order(s); }
  if (c == Undercity_Sewers || c == Thundering_Falls || c == Meticulous_Archive || c == Hedge_Maze || c == Underground_Mortuary || c == Commercial_District || c == Raucous_Theater || c == Elegant_Parlor) surveil(s);
  if (card & NEW) draw(s);
  if (c == Great_Furnace || c == Seat_of_the_Synod || c == Vault_of_Whispers) { s.came++; for (int i = 0; i < s.np; i++) { if (s.p[i].c == Kappa_Cannoneer) s.p[i].n++; if (s.p[i].c == Drix_Interlacer) s.p[i].n++; } if (in_play(s, Weapons_Manufacturing)) for (int k = in_play(s, Weapons_Manufacturing); k--;) enter(s, T_Munitions); }
  landfall(s);
}
static bool play_land(S &s) {
  if (early && lands(s) >= 1 && in_hand(s, Strip_Mine)) { take(s, Strip_Mine); bury(s, Strip_Mine); left(s); s.stripped++; return true; }   /* used on you, not kept as a land */
  int bi = -1; double bv = -3;
  for (int i = 0; i < s.nh; i++) { int c = s.hand[i]; double v;
    if (flag(c, MDFC)) { v = lands(s) < 2 ? 1.2 : lands(s) < 3 ? 0.4 : -4; }
    else if (!is(c, LAND)) continue;
    else if (flag(c, FETCH)) { if (reach(s, F[ID(c)].mask, &v) < 0) v = 0.1; else { v += 0.3; if (in_play(s, Super_Shredder) || in_play(s, Moonshadow)) v += 1.5; } if (c & NEW) v += 1; }
    else v = land_value(s, c);
    if (v > bv) { bv = v; bi = i; } }
  if (bi < 0) { if (in_play(s, Icetill_Explorer)) { int g = -1; for (int i = 0; i < s.ngy; i++) if (is(s.gy[i], LAND) && (g < 0 || land_value(s, s.gy[i]) > land_value(s, s.gy[g]))) g = i; if (g >= 0) { int c = s.gy[g]; unbury(s, g); if (flag(c, FETCH)) { double v; int j = reach(s, F[ID(c)].mask, &v); bury(s, c); if (j >= 0) enter_land(s, pull(s, j)); } else enter_land(s, c); return true; } } return false; }
  int c = s.hand[bi]; drop(s, bi);
  if (flag(c, FETCH)) { if (c & NEW) draw(s); double v; int j = reach(s, F[ID(c)].mask, &v); s.life--; bury(s, c); left(s); if (!nodraw) landfall(s); if (j >= 0) enter_land(s, pull(s, j)); }
  else enter_land(s, c);
  return true;
}

/* ------------------------------------------------------------------------------------------ things entering */
static void ping(S &s, int k) { s.cum += k; }
static void army(S &s) { int a = at(s, T_Army); if (a >= 0) s.p[a].n++; else { enter(s, T_Army); a = at(s, T_Army); if (a >= 0) s.p[a].n = 1; } }
static void bent(S &s) {                                     /* earthbend: a land becomes a 1/1 that's still a land */
  for (int i = 0; i < s.nl; i++) { int c = ID(s.land[i]); if (F[c].flags & (LEGEND | FETCH)) continue; int m = F[c].mask | (in_lands(s, Yavimaya_Cradle_of_Growth) ? G : 0); s.land[i] = s.land[--s.nl];
    if (s.np < 44) s.p[s.np++] = {(u16)T_Bent_Land, 1, 0, 0, 0, (u8)m}; return; } }
static void atraxa(S &s) {                                   /* ten cards: they keep the best of each type */
  if (nodraw) return;
  int m = std::min(10, s.n - s.top), best[4] = {-1, -1, -1, -1}; double v[4] = {-1, -1, -1, -1};
  for (int i = 0; i < m; i++) { int c = ID(s.lib[s.top + i]), t = is(c, LAND) ? 0 : is(c, INSTANT) ? 1 : is(c, SORCERY) ? 2 : 3; double x = want(s, s.lib[s.top + i], 0); if (x > v[t]) { v[t] = x; best[t] = s.top + i; } }
  u16 keep[4], rest[10]; int k = 0, r = 0; for (int i = 0; i < m; i++) { int a = s.top + i; if (a == best[0] || a == best[1] || a == best[2] || a == best[3]) keep[k++] = s.lib[a]; else rest[r++] = s.lib[a]; }
  int n = s.n - s.top - m; memmove(s.lib + s.top, s.lib + s.top + m, n * sizeof(u16)); s.n = s.top + n; for (int i = 0; i < r; i++) s.lib[s.n++] = rest[i];
  for (int i = 0; i < k; i++) drawn(s, keep[i]);
}
static void discard_them(S &s) { s.disc++; }
static void enter(S &s, int c, int how) {                    /* how: 1 cast from hand, 2 leaves at end of turn, 4 has haste */
  if (s.np >= 44) return;
  if (c == Ajani_Nacatl_Pariah) { enter(s, T_Cat_Warrior); if (s.walker) return; if (in_play(s, c)) { int i = at(s, c); s.p[i] = s.p[--s.np]; bury(s, c); s.walker = 1; return; } }   /* a second Ajani dies, and he's a Cat, so the first one flips */
  if (F[c].flags & LEGEND && in_play(s, c)) { if (c < T_Spawn) bury(s, c); if (c == The_One_Ring) { int i = at(s, c); s.p[i].n = 0; s.p[i].tap = 0; } return; }
  Perm q = {(u16)c, 0, 0, (u8)((is(c, CREATURE) || c == Firdoch_Core) && !flag(c, HASTE) && !(how & 4)), 0, (u8)(how & 2 ? 99 : 0)};
  if (is(c, CREATURE)) { int g = in_play(s, Guide_of_Souls); s.energy += g; if (g) s.gained = 1; }
  if (c == Moonshadow) q.n = -6;
  if (c == Arcbound_Ravager) q.n = 1;
  s.p[s.np++] = q; int me = s.np - 1, twice = echoes(s);
  if (is(c, CREATURE) && colorless(c)) for (int i = 0; i < s.np; i++) if (i != me && s.p[i].c == Glaring_Fleshraker) ping(s, twice);
  if (is(c, ARTIFACT)) { s.came++;
    for (int i = 0; i < s.np; i++) { if (s.p[i].c == Kappa_Cannoneer) s.p[i].n++; if (i != me && s.p[i].c == Drix_Interlacer) s.p[i].n++; if (i != me && s.p[i].c == Tezzeret_Cruel_Captain) s.p[i].n++; }
    if (c < T_Spawn) for (int k = in_play(s, Weapons_Manufacturing); k--;) enter(s, T_Munitions); }
  switch (c) {
    case Orcish_Bowmasters: ping(s, 1); army(s); break;
    case Atraxa_Grand_Unifier: atraxa(s); break;
    case Pyrogoyf: ping(s, power(s, me)); break;
    case Thought_Knot_Seer: discard_them(s); break;
    case Grief: discard_them(s); break;
    case Juggernaut_Peddler: discard_them(s); break;
    case Quantum_Riddler: draw(s, s.nh <= 1 ? 2 : 1); break;
    case Faceless_Agent: for (int k = twice; k-- && !nodraw;) { int l[66], n = 0; for (int i = s.top; i < s.n; i++) if (is(s.lib[i], CREATURE) && flag(s.lib[i], ELDRAZI)) l[n++] = i; if (n) { int c2 = pull(s, l[rnd(n)]); drawn(s, c2); } } break;
    case Badgermole_Cub: bent(s); break;
    case Craterhoof_Behemoth: { int x = creatures(s); for (int i = 0; i < s.np; i++) if (is(s.p[i].c, CREATURE)) s.p[i].tmp = std::min(100, s.p[i].tmp + x); break; }
    case Krang_Master_Mind: while (s.nh < 4 && !nodraw && s.top < s.n) draw(s); break;
    case Amped_Raptor: s.energy += 2; if (how & 1 && !nodraw) { int c2 = -1; while (s.top < s.n) { c2 = ID(s.lib[s.top++]); if (!is(c2, LAND)) break; c2 = -1; }
        if (c2 >= 0 && F[c2].mv <= s.energy && c2 != Fatal_Push && c2 != Surgical_Extraction && c2 != Once_Upon_a_Time) { s.energy -= F[c2].mv; s.storm++;
          if (c2 == Lightning_Bolt) { ping(s, 3); bury(s, c2); } else if (c2 == Thoughtseize || c2 == Inquisition_of_Kozilek) { discard_them(s); bury(s, c2); } else if (!is(c2, INSTANT | SORCERY)) enter(s, c2, 1); else bury(s, c2); } } break;
    case The_One_Ring: s.p[me].n = 0; if (!nodraw) { s.p[me].tap = 1; s.p[me].n = 1; draw(s); } break;
    case Wrenn_and_Six: s.p[me].n = 3; break;
    case Fable_of_the_Mirror_Breaker: s.p[me].x = 1; enter(s, T_Goblin); break;
    case Tezzeret_Cruel_Captain: { s.p[me].n = 4; if (nodraw) break; int w = !in_play(s, Ghost_Lantern) && !in_hand(s, Ghost_Lantern) ? find(s, Ghost_Lantern) : -1; if (w < 0 && in_play(s, Glaring_Fleshraker)) w = find(s, Mox_Opal); if (w >= 0) { s.p[me].n = 1; drawn(s, pull(s, w)); } break; }
    case Wary_Zone_Guard: s.p[me].tap = 1; break;
  }
}

/* ------------------------------------------------------------------------------------------ casting */
static void infinite(S &s) { s.cum += DEAD; }
/* Basking Broodscale with Ghost Lantern attached: every Spawn that dies puts a counter on Broodscale, which makes another Spawn. */
static bool broodscale(S &s) {
  int b = at(s, Basking_Broodscale), l = at(s, Ghost_Lantern); if (b < 0 || l < 0) return false;
  if (s.p[l].x != 1) { if (!pay_for(s, 0, 1)) return false; s.p[l].x = 1; b = at(s, Basking_Broodscale); }
  if (!in_play(s, T_Spawn) && !pay_for(s, G, 1)) return false;
  if (in_play(s, Glaring_Fleshraker) || in_hand(s, Glaring_Fleshraker)) { infinite(s); return true; }
  s.p[b].n = 60; return true;                                /* no way to finish now, but it's huge */
}
static void free_spells(S &s) {                              /* Omniscience is in play */
  for (int go = 0; go < 12; go++) {
    if (in_hand(s, Emrakul_the_Aeons_Torn)) { infinite(s); return; }   /* an extra turn, and it attacks for 15 */
    if (nodraw) return;
    static const int first[] = {Atraxa_Grand_Unifier, Brainstorm, Ponder, Stock_Up, Mystical_Tutor}; int c = -1;
    for (int f : first) if (in_hand(s, f)) { c = f; break; }
    if (c < 0) return;
    take(s, c); s.storm++;
    if (c == Atraxa_Grand_Unifier) { enter(s, c); continue; }
    if (c == Brainstorm) { draw(s, 3); if (s.nh > 1) { put_back(s); put_back(s); } } else if (c == Ponder) draw(s); else if (c == Stock_Up) { for (int k = 0; k < 2; k++) { int b = best_of(s, 5 - k); if (b >= 0) { drawn(s, s.lib[b]); for (int i = b; i > s.top; i--) s.lib[i] = s.lib[i - 1]; s.top++; } } }
    bury(s, c); }
}
static void grab(S &s, int i) { if (i >= 0) drawn(s, pull(s, i)); }
static void to_top(S &s, int i) { if (i < 0) return; int c = pull(s, i); s.lib[--s.top] = c; }
static void sac_land(S &s) { int b = -1; double v = 99; for (int i = 0; i < s.nl; i++) { int c = ID(s.land[i]); if (c == Dark_Depths || c == Thespians_Stage || c == Field_of_the_Dead) continue; double x = c == Ancient_Tomb ? 3 : c == Strip_Mine ? 0.5 : 1; if (x < v) { v = x; b = i; } } if (b >= 0) { bury(s, s.land[b]); s.land[b] = s.land[--s.nl]; left(s); } }
static int depths_target(const S &s) { int d = in_lands(s, Dark_Depths) || in_hand(s, Dark_Depths), t = in_lands(s, Thespians_Stage) || in_hand(s, Thespians_Stage); if (!d) { int i = find(s, Dark_Depths); if (i >= 0) return i; } if (!t) { int i = find(s, Thespians_Stage); if (i >= 0) return i; } int i = find(s, Ancient_Tomb); return i >= 0 ? i : best_where(s, [](int c) { return is(c, LAND); }); }

static void cast(S &s, Opt o) {                              /* it's been paid for */
  int c = o.c; bool alt = o.m == ALT; if (!alt && warp(c) >= 0 && s.exile[warp(c)] > 0) s.exile[warp(c)]--; else take(s, c);
  if (c == Troll_of_Khazad_dum && alt) { bury(s, c); if (!nodraw) grab(s, best_where(s, [](int k) { return is(k, LAND) && F[k].kinds & B; })); return; }
  s.storm++; s.cast_any = 1; s.spells++;
  bool spell = !is(c, CREATURE), art = is(c, ARTIFACT), clear = colorless(c); int twice = echoes(s), copies = clear ? twice - 1 : 0;
  if (spell) { for (int k = in_play(s, Dragons_Rage_Channeler); k--;) surveil(s); for (int i = 0; i < s.np; i++) if (s.p[i].c == T_Monk || s.p[i].c == Pinnacle_Monk) s.p[i].tmp++; }
  if (spell) for (int i = 0; i < s.np; i++) if (s.p[i].c == Anthropological_Mission) { s.p[i].n++; if (!nodraw) { draw(s); if (s.p[i].n < 3 && s.nh) { int w = worst(s); bury(s, s.hand[w]); drop(s, w); } } }
  if (spell && s.boon) { s.boon = 0; draw(s); }
  if (art) for (int k = in_play(s, Pinnacle_Emissary); k--;) enter(s, T_Drone);
  if (clear) for (int k = in_play(s, Glaring_Fleshraker) * twice; k--;) enter(s, T_Spawn);
  if (s.storm == 2) for (int k = in_play(s, Cori_Steel_Cutter); k--;) { enter(s, T_Monk, 4); s.p[s.np - 1].n = 1; }
  for (int time = 0; time <= copies; time++) switch (c) {
    /* cards that find cards */
    case Brainstorm: if (nodraw) break; draw(s, 3); if (s.nh > 1) { put_back(s); put_back(s); if (s.top + 1 < s.n && want(s, s.lib[s.top], 0) < want(s, s.lib[s.top + 1], 0)) std::swap(s.lib[s.top], s.lib[s.top + 1]); } break;
    case Ponder: { if (nodraw) break; int m = std::min(3, s.n - s.top); for (int i = 0; i < m; i++) for (int j = i + 1; j < m; j++) if (want(s, s.lib[s.top + j], 0) > want(s, s.lib[s.top + i], 0)) std::swap(s.lib[s.top + i], s.lib[s.top + j]);
        if (m && want(s, s.lib[s.top], 0) < 3) shuffle(s); draw(s); break; }
    case Consider: if (!nodraw) { surveil(s); draw(s); } break;
    case Thought_Scour: if (!nodraw) { for (int i = 0; i < 2 && s.top < s.n; i++) bury(s, s.lib[s.top++]); draw(s); } break;
    case Stock_Up: if (!nodraw) for (int k = 0; k < 2; k++) { int b = best_of(s, 5 - k); if (b >= 0) { drawn(s, s.lib[b]); for (int i = b; i > s.top; i--) s.lib[i] = s.lib[i - 1]; s.top++; } } break;
    case Treasure_Cruise: { int d = std::min(7, s.ngy); bool keep = in_play(s, Nethergoyf) || in_play(s, Dragons_Rage_Channeler);
        for (int k = 0; k < d; k++) { int w = s.ngy - 1; if (keep) for (int i = 0; i < s.ngy; i++) { int seen = 0; for (int j = 0; j < s.ngy; j++) seen += F[ID(s.gy[j])].types == F[ID(s.gy[i])].types; if (seen > 1) { w = i; break; } } unbury(s, w); } draw(s, 3); break; }
    case Mystical_Tutor: if (!nodraw) to_top(s, best_where(s, [](int k) { return is(k, INSTANT | SORCERY); })); break;
    case Demonic_Tutor: if (!nodraw) { if (deck == 12) { int i = depths_target(s); grab(s, i); } else grab(s, best_where(s, [](int) { return true; })); } break;
    case Once_Upon_a_Time: if (!nodraw) { int b = -1; double v = -1; for (int i = s.top; i < s.n && i < s.top + 5; i++) if (is(s.lib[i], LAND | CREATURE)) { double x = want(s, s.lib[i], 0); if (x > v) { v = x; b = i; } } if (b >= 0) { drawn(s, s.lib[b]); s.lib[b] = s.lib[s.top]; s.top++; } } break;
    case Malevolent_Rumble: enter(s, T_Spawn); if (!nodraw) { int b = -1; double v = -1; for (int i = s.top; i < s.n && i < s.top + 4; i++) if (!is(s.lib[i], INSTANT | SORCERY)) { double x = want(s, s.lib[i], 0); if (x > v) { v = x; b = i; } } int m = std::min(4, s.n - s.top); for (int i = 0; i < m; i++) { if (s.top + i == b) drawn(s, s.lib[b]); else bury(s, s.lib[s.top + i]); } s.top += m; } break;
    case Repeal: draw(s, 1); break;
    case Boomerang_Basics: draw(s, 1); break;
    case Crop_Rotation: { sac_land(s); if (!nodraw) { int i = depths_target(s); if (i >= 0) enter_land(s, pull(s, i)); } break; }
    /* the plan */
    case Entomb: { int i = find(s, deck == 1 ? Atraxa_Grand_Unifier : Atraxa_Grand_Unifier); if (i >= 0) bury(s, pull(s, i)); break; }
    case Reanimate: { int f = fat(s); if (f < 0) break; for (int i = 0; i < s.ngy; i++) if (ID(s.gy[i]) == f) { unbury(s, i); break; } s.life -= F[f].mv; enter(s, f); break; }
    case Show_and_Tell: { static const int what[] = {0, 0, Emrakul_the_Aeons_Torn, Atraxa_Grand_Unifier, Omniscience, Sneak_Attack}; int x = what[o.m]; if (in_hand(s, x)) { take(s, x); enter(s, x); if (x == Omniscience) free_spells(s); } break; }
    case Omniscience: enter(s, c); free_spells(s); break;
    case Natural_Order: { int w = -1; for (int i = 0; i < s.np; i++) if (is(s.p[i].c, CREATURE) && F[s.p[i].c].color & G && (w < 0 || V[s.p[i].c] + (s.p[i].tap ? -2 : 0) < V[s.p[w].c] + (s.p[w].tap ? -2 : 0))) w = i; if (w < 0) break; gone(s, w); static const int what[] = {0, 0, Craterhoof_Behemoth, Atraxa_Grand_Unifier, Nadu_Winged_Wisdom}; int i = find(s, what[o.m]); if (i >= 0) { int k = pull(s, i); enter(s, k); } break; }
    case Green_Suns_Zenith: { static const int what[] = {0, Delighted_Halfling, Badgermole_Cub, Nadu_Winged_Wisdom, 0, 0, 0, Atraxa_Grand_Unifier, Craterhoof_Behemoth}; int i = find(s, what[o.m]); if (i < 0 && o.m == 1) i = find(s, Deathrite_Shaman); if (i >= 0) enter(s, pull(s, i)); break; }
    case Doomsday: s.piled = s.turn; break;
    case Underworld_Breach: enter(s, c, 1); if (s.dd && in_yard(s, Brain_Freeze) && s.ngy >= 4 && pay_for(s, U, 1)) infinite(s); break;
    case Experimental_Synthesizer: enter(s, c, 1); draw(s); break;
    case Brain_Freeze: if (s.dd && s.storm >= 2) infinite(s); break;   /* two copies mill the five cards you have left */
    case Kozileks_Command: for (int i = 0; i < o.m; i++) enter(s, T_Spawn); if (!nodraw) { for (int i = 0; i < o.m && s.top < s.n && want(s, s.lib[s.top], 0) < 2.6; i++) { int k = s.lib[s.top++]; to_bottom(s, k); } draw(s); } break;
    /* damage and discard */
    case Lightning_Bolt: ping(s, 3); break;
    case Galvanic_Blast: ping(s, artifacts(s) >= 3 ? 4 : 2); break;
    case Illuminating_Lash: ping(s, 3); s.boon = 1; break;
    case Thoughtseize: s.life -= 2; discard_them(s); break;
    case Inquisition_of_Kozilek: discard_them(s); break;
    /* permanents */
    case Mishras_Bauble: case Urzas_Bauble: s.bauble++; left(s); bury(s, c); s.came++; for (int i = 0; i < s.np; i++) { if (s.p[i].c == Kappa_Cannoneer) s.p[i].n++; if (s.p[i].c == Drix_Interlacer) s.p[i].n++; } for (int k = in_play(s, Weapons_Manufacturing); k--;) enter(s, T_Munitions); break;
    case Grief: if (alt) { int w = -1; double v = 99; for (int i = 0; i < s.nh; i++) if (black_card(s.hand[i])) { double x = want(s, s.hand[i], 1); if (x < v) { v = x; w = i; } } if (w >= 0) drop(s, w); discard_them(s); bury(s, c); left(s); break; } enter(s, c, 1); break;
    case Sage_of_the_Skies: enter(s, c, 1); if (s.storm >= 2) enter(s, c); break;
    case Sowing_Mycospawn: enter(s, c, 1); if (!nodraw) for (int k = twice; k--;) { int i = deck == 12 ? depths_target(s) : best_where(s, [](int k2) { return is(k2, LAND); }); if (i >= 0) { int l = pull(s, i); if (flag(l, FETCH)) { double v; int j = reach(s, F[ID(l)].mask, &v); bury(s, l); if (j >= 0) enter_land(s, pull(s, j)); } else enter_land(s, l); } } break;
    case Quantum_Riddler: enter(s, c, alt ? 2 : 1); break;
    case Pinnacle_Emissary: enter(s, c, alt ? 2 : 1); break;
    case Ragavan_Nimble_Pilferer: if (alt) { enter(s, c, 4); int i = at(s, c); if (i >= 0) s.p[i].x = 98; } else enter(s, c, 1); break;
    default: if (!is(c, INSTANT | SORCERY)) enter(s, c, 1); break;
  }
  if (is(c, INSTANT | SORCERY) && c != Green_Suns_Zenith) bury(s, c);
}

/* ------------------------------------------------------------------------------------------ how much each play is worth */
static double val(const S &s, Opt o) {
  int c = o.c; double v = V[c] + (((digs && s.dd) || (looks == 1 && !s.dd && !counters(s))) && PRIO[c] == 20 && !is(c, CREATURE) ? 4 : 0) + (looks && is_hate(c) ? 3 : 0);   /* post-board, hate comes first */ bool alt = o.m == ALT, dead = flag(c, LEGEND) && in_play(s, c);
  switch (c) {
    case Ragavan_Nimble_Pilferer: return dead ? 0 : alt ? 2.0 : 2.6;
    case Troll_of_Khazad_dum: return alt ? (in_hand(s, Reanimate) ? (s.nm >= 2 ? 7 : 4) : needs_land(s, 0) < 4 ? 2 : 0.8) : v;
    case Grief: if (alt) { int k = -1; for (int i = 0; i < s.nh; i++) k += black_card(s.hand[i]); return k < 1 ? -9 : in_hand(s, Reanimate) ? 3 : looks ? 4 : -1.5; } return v;
    case Quantum_Riddler: return alt ? 1.4 + (in_play(s, Phelia_Exuberant_Shepherd) ? 4 : 0) : v;
    case Reanimate: { int f = fat(s); return f < 0 ? -9 : V[f] * 1.4 + 1; }
    case Entomb: return in_yard(s, Atraxa_Grand_Unifier) || in_play(s, Atraxa_Grand_Unifier) || in_hand(s, Atraxa_Grand_Unifier) || find(s, Atraxa_Grand_Unifier) < 0 ? -1 : !in_hand(s, Reanimate) ? 0.3 : s.nm >= 2 ? 12 : lands(s) >= 2 || needs_land(s, 0) > lands(s) ? 1.5 : 5;
    case Show_and_Tell: { static const double x[] = {0, 0, 16, 9, 1, 3}; static const int what[] = {0, 0, Emrakul_the_Aeons_Torn, Atraxa_Grand_Unifier, Omniscience, Sneak_Attack}; if (!in_hand(s, what[o.m]) || (flag(what[o.m], LEGEND) && in_play(s, what[o.m]))) return -9; if (o.m == 4) return in_hand(s, Emrakul_the_Aeons_Torn) ? 25 : in_hand(s, Atraxa_Grand_Unifier) ? 12 : 1.5; return x[o.m]; }
    case Sneak_Attack: return dead || in_play(s, c) ? 0 : in_hand(s, Emrakul_the_Aeons_Torn) || in_hand(s, Atraxa_Grand_Unifier) ? 8 : 4;
    case Omniscience: return 30;
    case Natural_Order: { int g = 0; for (int i = 0; i < s.np; i++) g += is(s.p[i].c, CREATURE) && F[s.p[i].c].color & G; if (!g) return -9; if (o.m == 2) return find(s, Craterhoof_Behemoth) < 0 ? -9 : creatures(s) >= 5 ? 12 : 5; if (o.m == 3) return find(s, Atraxa_Grand_Unifier) < 0 ? -9 : 8.5; return in_play(s, Nadu_Winged_Wisdom) || find(s, Nadu_Winged_Wisdom) < 0 ? -9 : 4; }
    case Green_Suns_Zenith: { static const int what[] = {0, Delighted_Halfling, Badgermole_Cub, Nadu_Winged_Wisdom, 0, 0, 0, Atraxa_Grand_Unifier, Craterhoof_Behemoth}; if (o.m > 8 || !what[o.m] || find(s, what[o.m]) < 0 || (flag(what[o.m], LEGEND) && in_play(s, what[o.m]))) return -9; return o.m == 8 ? 12 : V[what[o.m]] - 0.4; }
    case Lightning_Greaves: return in_play(s, c) ? 0 : in_play(s, Nadu_Winged_Wisdom) ? 7 : in_hand(s, Nadu_Winged_Wisdom) ? 3 : 1;
    case Cori_Steel_Cutter: return v - 1.2 * in_play(s, c);
    case Basking_Broodscale: return in_play(s, c) ? 1.5 : in_play(s, Ghost_Lantern) || in_hand(s, Ghost_Lantern) ? 6 : v;
    case Ghost_Lantern: return in_play(s, c) ? 0 : in_play(s, Basking_Broodscale) || in_hand(s, Basking_Broodscale) ? 6 : 0.4;
    case Engineered_Explosives: return in_hand(s, Mox_Opal) || in_play(s, Mox_Opal) ? 0.4 : -0.3;
    case Underworld_Breach: return s.dd && in_yard(s, Brain_Freeze) && s.ngy >= 4 ? 40 : -9;
    case Exploration: { int l = 0; for (int i = 0; i < s.nh; i++) l += is(s.hand[i], LAND); return in_play(s, c) ? 0 : l ? 2.6 : 0.8; }
    case Crop_Rotation: { bool d = in_lands(s, Dark_Depths) || in_hand(s, Dark_Depths), t = in_lands(s, Thespians_Stage) || in_hand(s, Thespians_Stage); return d && t ? 0.3 : d || t ? 6 : lands(s) >= 2 ? 2.6 : 0.6; }
    case Demonic_Tutor: return deck == 12 ? (in_lands(s, Dark_Depths) && in_lands(s, Thespians_Stage) ? 0.5 : 4) : v;
    case Brain_Freeze: return s.dd && s.storm >= 1 ? 40 : -9;
    case Doomsday: return s.piled ? -9 : 20;
    case Dark_Ritual: return -0.6;
    case Goblin_Bombardment: return in_play(s, c) ? 0.1 : creatures(s) >= 2 ? v + 0.7 : v - 1.4;
    case Juggernaut_Peddler: case Thoughtseize: case Inquisition_of_Kozilek: case Duress: return s.disc && !in_play(s, c) ? v - 0.9 : v;
    case Lightning_Bolt: case Galvanic_Blast: case Illuminating_Lash: return s.dd ? v : -1;
    case Kozileks_Command: return 0.6 + 0.55 * o.m * (1 + 1.5 * in_play(s, Glaring_Fleshraker));
    case Chalice_of_the_Void: return in_play(s, c) ? 0.1 : v;
    case Once_Upon_a_Time: return v;
    case Craterhoof_Behemoth: return creatures(s) >= 3 ? 9 : 3;
    case Thassas_Oracle: case Narcomoeba: return 0;
  }
  if (dead) return 0.05;
  return v;
}

/* Plays that win the game or nearly, before anything else gets the mana */
static void combos(S &s) {
  while (in_play(s, Sneak_Attack)) { int c = in_hand(s, Emrakul_the_Aeons_Torn) ? Emrakul_the_Aeons_Torn : in_hand(s, Atraxa_Grand_Unifier) ? Atraxa_Grand_Unifier : -1; if (c < 0 || !pay_for(s, R, 0)) break; take(s, c); enter(s, c, 6); }
  if (in_play(s, Omniscience)) free_spells(s);
  if (in_play(s, Basking_Broodscale) && in_play(s, Ghost_Lantern)) broodscale(s);
  int ds = -1, dd = -1; for (int i = 0; i < s.nl; i++) { if (ID(s.land[i]) == Thespians_Stage) ds = i; if (ID(s.land[i]) == Dark_Depths) dd = i; }
  if (ds >= 0 && dd >= 0 && !in_play(s, T_Marit_Lage)) {      /* Stage needs two other mana. It's a 20/20 that attacks next turn */
    int k = -1; for (int i = 0; i < s.nm; i++) if (s.m[i].mask == F[Thespians_Stage].mask && s.m[i].kind == K_LAND) k = i;
    if (s.nm >= 3 && k >= 0) { spend(s, 1u << k); if (pay_for(s, 0, 2)) { bury(s, s.land[dd]); if (ds > dd) std::swap(ds, dd); s.land[ds] = s.land[--s.nl]; if (dd < s.nl) s.land[dd] = s.land[--s.nl]; else s.nl--; enter(s, T_Marit_Lage); s.p[s.np - 1].sick = 1; } } }
}
/* The most they get out of what's in play and the mana that's left. all: going for damage now, whatever it costs them later. */
static void activate(S &s, bool all) {
  combos(s);
  for (int i = 0; i < s.np; i++) if (s.p[i].c == Basking_Broodscale && !s.p[i].n) { if (!pay_for(s, G, 1)) break; for (int j = 0; j < s.np; j++) if (s.p[j].c == Basking_Broodscale && !s.p[j].n) { s.p[j].n = 1; break; } enter(s, T_Spawn); i = -1; }   /* adapt */
  for (int i = 0; i < s.np; i++) if (s.p[i].c == Firdoch_Core && !s.p[i].sick && !s.p[i].tap) {      /* {4}: a 4/4 this turn, if it hasn't made mana */
    int k = -1; for (int j = 0; j < s.nm; j++) if (s.m[j].kind == K_ROCK && s.m[j].mask == ANY) k = j; if (k < 0 || s.nm < 5) break; Src own = s.m[k]; s.m[k] = s.m[--s.nm]; order(s); if (!pay_for(s, 0, 4)) { s.m[s.nm++] = own; order(s); break; } for (int j = 0; j < s.np; j++) if (s.p[j].c == Firdoch_Core && !s.p[j].sick && !s.p[j].tap) { s.p[j].tap = 1; break; } s.cum += 4; i = -1; }
  if (all && in_hand(s, Sokenzan_Crucible_of_Defiance) && pay_for(s, R, 3)) { take(s, Sokenzan_Crucible_of_Defiance); enter(s, T_Spirit, 4); enter(s, T_Spirit, 4); }
  int cut = in_play(s, Cori_Steel_Cutter);                    /* equip a creature that can't attack yet, or any other */
  while (cut-- > 0) { int b = -1; for (int i = 0; i < s.np; i++) if (is(s.p[i].c, CREATURE) && !s.p[i].tap && (b < 0 || power(s, i) + 5 * s.p[i].sick > power(s, b) + 5 * s.p[b].sick)) b = i; if (b < 0 || !pay_for(s, R, 1)) break; s.p[b].sick = 0; s.p[b].tmp++; }
  if (in_play(s, T_Reflection)) { int r = at(s, T_Reflection), b = -1; for (int i = 0; i < s.np; i++) if (i != r && is(s.p[i].c, CREATURE) && !flag(s.p[i].c, LEGEND) && s.p[i].c < T_Spawn && (b < 0 || F[s.p[i].c].pow > F[s.p[b].c].pow)) b = i;
    if (b >= 0 && ready(s.p[r]) && pay_for(s, 0, 1)) { r = at(s, T_Reflection); s.p[r].tap = 1; enter(s, s.p[b].c, 6); } }
}
static bool drain(S &s) { int i = -1; for (int j = 0; j < s.np; j++) if (s.p[j].c == Deathrite_Shaman && ready(s.p[j])) { i = j; break; } if (i < 0 || !spell_in_yard(s)) return false;
  /* it can't tap for the mana as well: with every other Deathrite's mana counted, take this one's out */
  int open = 0, able = 0, at_ = -1; for (int j = 0; j < s.nm; j++) if (s.m[j].kind == K_SHAMAN) { open++; at_ = j; } for (int j = 0; j < s.np; j++) able += s.p[j].c == Deathrite_Shaman && ready(s.p[j]);
  Src gone_ = {0, 0, 0}; bool out_ = open >= able && at_ >= 0; if (out_) { gone_ = s.m[at_]; s.m[at_] = s.m[--s.nm]; order(s); }
  s.p[i].sick = 1; bool ok = pay_for(s, B, 0); s.p[i].sick = 0; if (!ok) { if (out_) { s.m[s.nm++] = gone_; order(s); } return false; } s.p[i].tap = 1; ping(s, 2);
  for (int j = 0; j < s.ngy; j++) if (is(s.gy[j], INSTANT | SORCERY)) { unbury(s, j); return true; } if (s.dd) s.dd = 1; return true; }

static bool cat(int c) { return c == Ocelot_Pride || c == T_Cat_Warrior || c == T_Cat; }
static bool red(const S &s) { return in_play(s, Goblin_Bombardment) || in_play(s, Amped_Raptor) || in_play(s, Ragavan_Nimble_Pilferer); }
static void avenger(S &s) { enter(s, T_Cat_Warrior); if (red(s)) s.cum += creatures(s); }                        /* flipped Ajani: a Cat, and damage for each creature */
static void attack(S &s, bool all) {
  if (s.walker == 1) avenger(s);
  for (int g = in_play(s, Guide_of_Souls); g-- && s.energy >= 3;) { int b = -1; for (int i = 0; i < s.np; i++) if (ready(s.p[i]) && (b < 0 || power(s, i) > power(s, b))) b = i; if (b < 0) break; s.energy -= 3; s.p[b].n += 2; }
  { int o = at(s, Ocelot_Pride); if (o >= 0 && ready(s.p[o])) s.gained = 1; }
  for (int k = in_play(s, Eldrazi_Linebreaker) * echoes(s); k--;) { int b = -1; for (int i = 0; i < s.np; i++) if (is(s.p[i].c, CREATURE) && !s.p[i].tap && (b < 0 || power(s, i) + 9 * s.p[i].sick > power(s, b) + 9 * s.p[b].sick)) b = i; if (b >= 0) { s.p[b].sick = 0; s.p[b].tmp += eldrazi(s); } }
  while (drain(s)) {}
  int frog = -1, rav = -1, boast = 0, hit = 0; u16 who[44]; int nw = 0; bool own = !all; uint64_t hitting = 0;
  if (in_play(s, Phelia_Exuberant_Shepherd)) { int i = at(s, Phelia_Exuberant_Shepherd); if (ready(s.p[i])) { int r = -1; for (int j = 0; j < s.np; j++) if (s.p[j].c == Quantum_Riddler) r = j; if (r >= 0) { if (own) { s.p[r].x = 97; s.p[i].x = 1; } } } }
  for (int i = 0; i < s.np; i++) { Perm &p = s.p[i]; if (!ready(p) || p.x == 97) continue; int d = power(s, i) * (flag(p.c, DOUBLE) ? 2 : 1); s.cum += d; hit += d; who[nw++] = p.c; if (d) hitting |= 1ull << i; if (p.c != Atraxa_Grand_Unifier) p.tap = 1;
    if (p.c == Psychic_Frog) frog = i; if (p.c == Arcbound_Ravager) rav = i; if (p.c == Broadside_Bombardiers) boast++; }
  if (rav < 0) for (int i = 0; i < s.np; i++) if (s.p[i].c == Arcbound_Ravager) rav = -2;
  if (all && frog >= 0) s.cum += s.nh;                       /* discard your hand to it */
  if (rav != -1 && all) {                                    /* sacrifice what isn't already dealing damage: +1/+1 each, and Munitions deal 2 */
    int k = 0; for (int i = 0; i < s.np; i++) if (is(s.p[i].c, ARTIFACT) && i != rav && !(hitting >> i & 1)) { k++; if (s.p[i].c == T_Munitions) s.cum += 2; }
    if (rav >= 0) { for (int i = 0; i < s.nl; i++) { int c = ID(s.land[i]); k += c == Great_Furnace || c == Seat_of_the_Synod; } s.cum += k; } }
  for (; boast > 0; boast--) { int b = -1; double bv = -99; for (int i = 0; i < s.np; i++) { int c = s.p[i].c; if (!is(c, CREATURE | ARTIFACT) || c == Broadside_Bombardiers) continue; double x = all ? F[c].mv : s.dd ? F[c].mv * 0.8 - (c >= T_Spawn ? 0.5 : V[c]) + 1.6 : -9; if (x > bv) { bv = x; b = i; } }
    if (b < 0 || (!all && bv <= 0)) break; int m = F[s.p[b].c].mv; ping(s, 2 + m); gone(s, b); }
  if (all && in_play(s, Goblin_Bombardment)) {              /* sacrifice the lot. With Ajani and another Cat: one Cat, flip him, make a Cat, deal that much, then the rest */
    int body = creatures(s), cats = 0; for (int i = 0; i < s.np; i++) cats += cat(s.p[i].c); s.cum += in_play(s, Ajani_Nacatl_Pariah) && cats ? std::max(body, 1 + 2 * (body - 1)) : body; }
  if (all) return;
  if (in_play(s, Goblin_Bombardment) && in_play(s, Ajani_Nacatl_Pariah)) { int c = -1; for (int i = 0; i < s.np; i++) if (cat(s.p[i].c) && (c < 0 || power(s, i) < power(s, c))) c = i; if (c >= 0) { gone(s, c); s.cum++; int i = at(s, Ajani_Nacatl_Pariah); s.p[i] = s.p[--s.np]; s.walker = 1; avenger(s); s.walker = 2; } }
  for (int i = 0; i < nw; i++) switch (who[i]) {              /* what attacking gets them */
    case Hydroponics_Architect: { int l[66], k = 0; for (int j = s.top; j < s.n; j++) if (is(s.lib[j], LAND)) l[k++] = j; if (k) s.lib[l[rnd(k)]] |= NEW; break; }
    case Psychic_Frog: draw(s); break;
    case Thieving_Magpie: draw(s); break;
    case Ragavan_Nimble_Pilferer: enter(s, T_Treasure); break;
    case T_Goblin: enter(s, T_Treasure); break;
    case Landlore_Navigator: enter(s, T_Map); break;
    case Barrowgoyf: { int m = bits(types(s) | yours(s)), b = -1; double v = 0; for (int j = 0; j < m && s.top < s.n; j++) { int c = s.lib[s.top++]; if (is(c, CREATURE) && want(s, c, 0) > v) { if (b >= 0) bury(s, b); v = want(s, c, 0); b = c; } else bury(s, c); } if (b >= 0) drawn(s, b); break; }
    case Phelia_Exuberant_Shepherd: break; }
  (void)hit;
}

/* ------------------------------------------------------------------------------------------ choosing plays */
struct Plan { double v; int n, dmg; Opt o[12]; };
static double worth(const S &s0, const S &after, double v) {  /* once Doomsday has resolved, damage matters most */
  if (!s0.dd) return v;
  int next = 0; for (int i = 0; i < after.np; i++) if (is(after.p[i].c, CREATURE) && after.p[i].x < 97) next += power(after, i) * (flag(after.p[i].c, DOUBLE) ? 2 : 1);
  return 0.7 * v + 0.45 * std::min(20, next);
}
/* Their own Doomsday can win the same turn with a card that draws, mana for it and UU for the Oracle */
static bool same_turn(const S &s) { int blue = 0; for (int i = 0; i < s.nm; i++) blue += (s.m[i].mask & U) != 0; return s.piled && s.piled == s.turn && blue >= 3 && (in_hand(s, Brainstorm) || in_hand(s, Ponder) || in_hand(s, Consider) || in_hand(s, Thought_Scour)); }
/* Sheoldred takes 2 when you draw for your turn */
static void your_draw(S &s) { if (s.dd && in_play(s, Sheoldred_the_Apocalypse)) s.cum += 2; }
static int allin_damage(S t) { if (same_turn(t)) return t.cum + DEAD; activate(t, true); attack(t, true); your_draw(t); return t.cum; }
static void explore(const S &s, const Opt *opt, int no, int i, Plan &cur, Pip *p, int np, Plan &best, bool dmg, int depth) {
  { u8 use[24]; (void)use;
    if (dmg || s.dd) { S t = s; if (np) { u8 u[24]; if (!payable(s.m, s.nm, p, np, u)) return; uint32_t m = 0; for (int k = 0; k < np; k++) m |= 1u << u[k]; spend(t, m); }
      for (int k = 0; k < cur.n; k++) if (cur.o[k].m != 1000) cast(t, cur.o[k]);
      if (dmg) { int d = allin_damage(t); if (d > best.dmg) { best = cur; best.dmg = d; } }
      else { bool was = nodraw; double v = worth(s, t, cur.v) + 1.1 * std::min(30, t.cum - s.cum); nodraw = was; if (v > best.v) { best = cur; best.v = v; best.dmg = 0; } } }
    else if (cur.v > best.v) best = cur; }
  if (depth >= (s.nm > 11 ? 3 : s.nm > 8 ? 4 : 6) || cur.n >= 11) return;   /* they choose again after every play, so with lots of mana they needn't look as far ahead */
  for (int k = i; k < no; k++) {
    if (k > i && opt[k - 1].c == opt[k].c && opt[k - 1].m == opt[k].m) continue;
    int same = 0; for (int j = 0; j < cur.n; j++) same += cur.o[j].c == opt[k].c && cur.o[j].m != 1000; if (same >= in_hand(s, opt[k].c) + (warp(opt[k].c) >= 0 ? s.exile[warp(opt[k].c)] : 0) || (same && flag(opt[k].c, LEGEND))) continue;
    double v = val(s, opt[k]); if (v < -5) continue;
    if (opt[k].c == Reanimate && fat(s) < 0) continue;
    int m = cost(s, opt[k], p + np, cur.n); if (m < 0 || np + m > 22) continue;
    u8 use[24]; if (m && !payable(s.m, s.nm, p, np + m, use)) continue;
    double old = cur.v; cur.o[cur.n++] = opt[k]; cur.v += v - 0.02 - (same ? 0.15 : 0);
    explore(s, opt, no, k + 1, cur, p, np + m, best, dmg, depth + 1);
    cur.n--; cur.v = old; }
}
static int options(const S &s, Opt *opt, bool dmg) {
  int no = 0; auto add = [&](int c, int m) { if (no < 40) opt[no++] = {(u16)c, (u16)m}; };
  for (int i = 0; i < s.nh; i++) { int c = ID(s.hand[i]); if (is(c, LAND) || (hold && !dmg && c == HOLD)) continue;
    switch (c) {
      case Chrome_Mox: case Dark_Ritual: case Mox_Opal: case Mox_Jasper: case Force_of_Will: case Daze: case Force_of_Negation: case Fatal_Push: case Swords_to_Plowshares: case Stifle: case Pyrokinesis: case Emrakul_the_Aeons_Torn: case Prismatic_Ending: case Galvanic_Discharge: case Static_Prison:
      case Bloodchiefs_Thirst: case Sheoldreds_Edict: case Fragment_Reality: case Molten_Collapse: case Surgical_Extraction: case Lithomantic_Barrage: case Toxic_Deluge: case Shatterskull_Smashing: case Sundering_Eruption: case Sink_into_Stupor: case Legolass_Quick_Reflexes:
      case Stern_Scolding: case Flusterstorm: case Spell_Pierce: case Faerie_Macabre: case Sphere_of_Annihilation: case Thassas_Oracle: case Narcomoeba: case Unearth: case Consign_to_Memory: case Veil_of_Summer: case Abrade: case Snuff_Out: break;
      case Show_and_Tell: if (s.dd && s.turn >= noshow) break; for (int m = 2; m <= 5; m++) add(c, m); break;
      case Natural_Order: for (int m = 2; m <= 4; m++) add(c, m); break;
      case Green_Suns_Zenith: for (int m : {1, 2, 3, 7, 8}) add(c, m); break;
      case Kozileks_Command: for (int m = 1; m <= 6; m++) add(c, m); break;
      case Ragavan_Nimble_Pilferer: case Quantum_Riddler: case Pinnacle_Emissary: case Grief: case Troll_of_Khazad_dum: add(c, NORMAL); add(c, ALT); break;
      case Atraxa_Grand_Unifier: if (deck != 1 && deck != 2) add(c, NORMAL); break;
      default: add(c, NORMAL); } }
  for (int k = 0; k < 2; k++) { int c = k ? Pinnacle_Emissary : Quantum_Riddler; if (s.exile[k] && !in_hand(s, c)) add(c, NORMAL); }
  std::sort(opt, opt + no, [](const Opt &a, const Opt &b) { return PRIO[a.c] < PRIO[b.c] || (PRIO[a.c] == PRIO[b.c] && (a.c < b.c || (a.c == b.c && a.m < b.m))); });
  return no;
}
/* First the cards that make mana (each choice is its own copy of the game), then the best set of plays with it. */
static void ritual(S &s) { take(s, Dark_Ritual); s.storm++; s.cast_any = 1; bury(s, Dark_Ritual); for (int i = 0; i < 3; i++) float_mana(s, B, K_FLOAT); order(s); }
static void mox(S &s, int card) { take(s, Chrome_Mox); take(s, card); s.storm++; s.cast_any = 1; enter(s, Chrome_Mox); for (int k = in_play(s, Pinnacle_Emissary); k--;) enter(s, T_Drone); int i = s.np; while (i--) if (s.p[i].c == Chrome_Mox && !s.p[i].x) { s.p[i].x = F[card].color; break; } float_mana(s, F[card].color, K_ROCK); order(s); }
static void variants(const S &s, Plan cur, Plan &best, bool dmg, int stage) {
  { Opt opt[40]; int no = options(s, opt, dmg); Pip p[40]; explore(s, opt, no, 0, cur, p, 0, best, dmg, 0); }
  if (cur.n >= 3) return;
  if (stage == 0 && in_hand(s, Chrome_Mox)) for (int b = 1; b < 32; b <<= 1) {   /* imprint the card they want least of each color */
    int w = -1; double v = 99; for (int i = 0; i < s.nh; i++) { int c = ID(s.hand[i]); if (is(c, LAND | ARTIFACT) || !(F[c].color & b)) continue; double x = want(s, c, 1); if (x < v) { v = x; w = c; } } if (w < 0) continue;
    int less = 0; for (int q = 1; q < b; q <<= 1) less |= F[w].color & q; if (less) continue;
    S t = s; mox(t, w); Plan c2 = cur; c2.o[c2.n++] = {(u16)Chrome_Mox, 1000}; c2.o[c2.n++] = {(u16)w, 1000}; c2.v += (lands(s) < 3 ? 0.9 : 0.1) - 0.32 * v; variants(t, c2, best, dmg, 0); }
  if (in_hand(s, Dark_Ritual)) { S t = s; if (pay_for(t, B, 0)) { ritual(t); Plan c2 = cur; c2.o[c2.n++] = {(u16)Dark_Ritual, 1000}; c2.v += deck == 14 ? -0.2 : -0.9; variants(t, c2, best, dmg, 1); } }
}
static Plan plan(const S &s, bool dmg) {
  Plan cur = {0, 0, -1, {}}, best = {-1e9, 0, -1, {}}; bool was = nodraw; nodraw = true;
  if (hold && !dmg && in_hand(s, HOLD)) { S t = s; pay_for(t, F[HOLD].pip[0], 0); variants(t, cur, best, dmg, 0); }   /* keep the mana for it up */
  else variants(s, cur, best, dmg, 0);
  nodraw = was; return best;
}

static void show(const S &s, const char *what) {
  if (!trace) return;
  if (strcmp(what, "land") && strcmp(what, "end")) { if (strcmp(what, "draws")) printf("   casts %s (%d mana left%s)\n", what, s.nm, s.cum ? "" : ""); return; }
  if (!strcmp(what, "land")) { printf("   hand:"); for (int i = 0; i < s.nh; i++) printf(" %s%s,", F[ID(s.hand[i])].name, s.hand[i] & NEW ? "+" : ""); printf(" | lands:"); for (int i = 0; i < s.nl; i++) printf(" %s,", F[ID(s.land[i])].name); printf(" %d mana\n", s.nm); return; }
  printf("   board:"); for (int i = 0; i < s.np; i++) { printf(" %s", F[s.p[i].c].name); if (is(s.p[i].c, CREATURE)) printf(" %d%s", power(s, i), s.p[i].sick ? "*" : ""); printf(","); } printf(" | yard %d, life %d, %d in hand\n", s.ngy, s.life, s.nh);
}
static bool nadu(S &s) {                                      /* each creature can be targeted twice a turn for a card or a land */
  if (!in_play(s, Nadu_Winged_Wisdom) || !in_play(s, Lightning_Greaves)) return false;
  bool did = false; for (int i = 0; i < s.np && s.top < s.n; i++) while (is(s.p[i].c, CREATURE) && s.p[i].x < 2 && s.top < s.n) { s.p[i].x++; int c = s.lib[s.top++]; if (is(c, LAND)) { if (flag(c, FETCH)) { double v; int j = reach(s, F[ID(c)].mask, &v); bury(s, c); if (j >= 0) enter_land(s, pull(s, j)); } else enter_land(s, c); } else drawn(s, c); did = true; }
  return did;
}

/* Psychic Frog puts an Atraxa they drew in the graveyard, for a Reanimate they can cast now */
static void frog_food(S &s) {
  if (!in_play(s, Psychic_Frog) || !in_hand(s, Atraxa_Grand_Unifier) || !in_hand(s, Reanimate) || s.life <= F[Atraxa_Grand_Unifier].mv || in_play(s, Atraxa_Grand_Unifier) || in_yard(s, Atraxa_Grand_Unifier)) return;
  S t = s; if (!pay_for(t, B, 0)) return; take(s, Atraxa_Grand_Unifier); bury(s, Atraxa_Grand_Unifier); if (trace) printf("   discards Atraxa to Psychic Frog\n");
}
static void interlace(S &s) {                                /* Drix Interlacer: sacrifice it for half its count in cards */
  for (int i = 0; i < s.np; i++) if (s.p[i].c == Drix_Interlacer && !s.p[i].tap && s.p[i].n >= 4 && s.nh <= 4) { int k = s.p[i].n / 2; gone(s, i); draw(s, k); i = -1; if (trace) printf("   Interlacer draws %d\n", k); }
}
static bool (*COUNTER)(S &, const Opt &) = nullptr;           /* duel.cpp: would you counter this spell of theirs? */
static Src left_m[28]; static int left_n = 0;                /* the mana they didn't use on their last turn */
/* One turn. Returns the most damage they could have dealt in total by the end of it, going all in. */
static int turn(S &s, bool drawit) {
  s.turn++; s.gained = s.storm = s.revolt = s.drops = s.came = s.tapped = 0;
  for (int i = 0; i < s.np; i++) { s.p[i].tap = s.p[i].tmp = 0; s.p[i].sick = 0; if (is(s.p[i].c, CREATURE) && s.p[i].x < 90) s.p[i].x = s.p[i].c == T_Bent_Land ? s.p[i].x : 0; }
  draw(s, s.bauble); s.bauble = 0;
  for (int i = 0; i < s.np; i++) if (s.p[i].c == Fable_of_the_Mirror_Breaker) { s.p[i].x++; if (s.p[i].x == 2) { for (int k = 0; k < 2 && s.nh; k++) { int w = worst(s); if (want(s, s.hand[w], 1) > 2.4) break; bury(s, s.hand[w]); drop(s, w); draw(s); } } else { s.p[i] = s.p[--s.np]; enter(s, T_Reflection); s.p[s.np - 1].sick = 1; break; } }
  if (drawit) draw(s);
  show(s, "draws");
  if (s.piled && s.turn > s.piled && lands(s) + in_play(s, Chrome_Mox) >= 2) infinite(s);    /* they cast their own Doomsday last turn */
  untap_mana(s);
  { int i = at(s, The_One_Ring); if (i >= 0) { s.p[i].n++; draw(s, s.p[i].n); s.p[i].tap = 1; } }
  /* Brainstorm before a fetch, to shuffle the two worst cards away */
  { bool f = false; for (int i = 0; i < s.nh; i++) f |= flag(s.hand[i], FETCH); if (f && in_hand(s, Brainstorm) && lands(s) >= 1 && deck != 14 && pay_for(s, U, 0)) { cast(s, {(u16)Brainstorm, 0}); show(s, "Brainstorm"); } }
  int more = 1 + in_play(s, Exploration) + in_play(s, Icetill_Explorer); while (s.drops < more && play_land(s)) s.drops++;
  if (in_lands(s, Library_of_Alexandria) && s.nh == 7) for (int i = 0; i < s.nm; i++) if (s.m[i].mask == C && s.m[i].kind == K_LAND) { spend(s, 1u << i); draw(s); break; }
  if (in_play(s, Wrenn_and_Six)) { int l = -1; for (int i = 0; i < s.ngy; i++) if (is(s.gy[i], LAND) && (l < 0 || flag(s.gy[i], FETCH))) l = i; int w = at(s, Wrenn_and_Six); if (l >= 0 && !(s.dd && needs_land(s, 0) >= 3)) { drawn(s, s.gy[l]); unbury(s, l); s.p[w].n++; if (s.drops < more && play_land(s)) s.drops++; } else if (s.p[w].n > 1 || s.dd) { ping(s, 1); if (--s.p[w].n <= 0) gone(s, w); } }
  if (deck == 13) for (int go = 0; go < 4 && in_hand(s, Chrome_Mox); go++) { bool any = false; for (int i = 0; i < s.nh; i++) any |= !is(s.hand[i], LAND | ARTIFACT); if (any || !(in_play(s, Pinnacle_Emissary) || in_play(s, Kappa_Cannoneer) || in_play(s, Weapons_Manufacturing) || in_play(s, Landlore_Navigator) || in_play(s, Arcbound_Ravager) || artifacts(s) < 3)) break; take(s, Chrome_Mox); s.storm++; for (int k = in_play(s, Pinnacle_Emissary); k--;) enter(s, T_Drone); enter(s, Chrome_Mox); }
  if (deck == 13 || deck == 19) for (int go = 0; go < 10; go++) { int c = -1; for (int x : {Ornithopter, Mox_Opal, Mox_Jasper, Mishras_Bauble}) if (in_hand(s, x) && !((x == Mox_Opal || x == Mox_Jasper) && in_play(s, x))) { c = x; break; } if (c < 0) break; if (c == Mishras_Bauble && in_hand(s, Weapons_Manufacturing) && !in_play(s, Weapons_Manufacturing) && lands(s) >= 2) break; cast(s, {(u16)c, 0}); if (c == Mox_Opal && artifacts(s) >= 3) { float_mana(s, ANY, K_ROCK); order(s); } }
  show(s, "land");
  combos(s); frog_food(s);
  if (deck == 13) interlace(s);
  int start = s.cum, best; { Plan P = plan(s, true); best = std::max(s.cum, P.dmg); if (trace) { printf("   all in: %d with", P.dmg - s.cum); for (int i = 0; i < P.n; i++) printf(" %s,", F[P.o[i].c].name); printf("\n"); } }
  for (int go = 0; go < 14; go++) {
    if (nadu(s)) { while (s.drops < more && play_land(s)) s.drops++; order(s); show(s, "Nadu"); best = std::max(best, plan(s, true).dmg); }
    if (in_hand(s, Mox_Opal) && !in_play(s, Mox_Opal) && artifacts(s) >= 2) { cast(s, {(u16)Mox_Opal, 0}); float_mana(s, ANY, K_ROCK); order(s); }
    Plan P = plan(s, false); if (!P.n) break;
    if (P.o[0].m == 1000) { if (P.o[0].c == Chrome_Mox) { mox(s, P.o[1].c); show(s, "Chrome Mox"); } else { pay_for(s, B, 0); ritual(s); show(s, "Dark Ritual"); } bool only = P.n <= (P.o[0].c == Chrome_Mox ? 2 : 1); if (only && P.v <= 0) break; continue; }
    /* pay for the first play in a way that leaves the rest castable */
    Pip p[40]; int np = 0, first = 0; for (int i = 0; i < P.n; i++) { int m = cost(s, P.o[i], p + np, i); if (i == 0) first = m; np += std::max(0, m); }
    u8 use[40]; if (np && !payable(s.m, s.nm, p, np, use)) { np = first; if (np && !payable(s.m, s.nm, p, np, use)) break; }
    uint32_t u = 0; for (int i = 0; i < first; i++) u |= 1u << use[i];
    int d0 = s.draws, l0 = s.nl; spend(s, u); if (COUNTER && COUNTER(s, P.o[0])) { take(s, P.o[0].c); bury(s, P.o[0].c); continue; } cast(s, P.o[0]); (void)l0;
    if (is(P.o[0].c, ARTIFACT) && P.o[0].c == Firdoch_Core) { float_mana(s, ANY, K_ROCK); order(s); }
    if (P.o[0].c == Exploration || P.o[0].c == Icetill_Explorer) more++;
    while (s.drops < more && play_land(s)) s.drops++;
    show(s, F[P.o[0].c].name);
    combos(s); frog_food(s);
    if (deck == 13) interlace(s);
    if (s.draws != d0) best = std::max(best, plan(s, true).dmg);
    if (same_turn(s)) infinite(s);
    if (s.cum >= DEAD) break;
  }
  activate(s, false); best = std::max(best, s.cum); attack(s, false);
  /* second main phase */
  for (int i = 0; i < s.np; i++) if (s.p[i].c == Wary_Zone_Guard && s.p[i].tap) { s.p[i].n++; int g = -1; for (int j = 0; j < s.ngy; j++) if (is(s.gy[j], LAND) && (g < 0 || land_value(s, s.gy[j]) > land_value(s, s.gy[g]))) g = j; if (g >= 0) { int c = s.gy[g]; unbury(s, g); if (flag(c, FETCH)) { double v; int j = reach(s, F[ID(c)].mask, &v); bury(s, c); left(s); if (j >= 0) enter_land(s, pull(s, j)); } else enter_land(s, c); } }
  if (s.gained) for (int k = in_play(s, Ocelot_Pride); k--;) enter(s, T_Cat);
  if (s.walker == 2) s.walker = 1;
  if (in_play(s, Landlore_Navigator) && s.came >= 2) for (int k = in_play(s, Landlore_Navigator); k--;) enter(s, Thieving_Magpie);
  for (int i = s.np; i--;) { int x = s.p[i].x, c = s.p[i].c; if (!is(c, CREATURE)) continue;
    if (x == 99) { gone(s, i, false); if (c == Emrakul_the_Aeons_Torn) to_bottom(s, c); else if (c == Atraxa_Grand_Unifier) bury(s, c); else if (warp(c) >= 0) s.exile[warp(c)]++; }
    else if (x == 98) { gone(s, i, false); if (s.nh < 24) s.hand[s.nh++] = c; }
    else if (x == 97) { s.p[i] = s.p[--s.np]; int ph = at(s, Phelia_Exuberant_Shepherd); if (ph >= 0) s.p[ph].n++; enter(s, c); } }
  your_draw(s); best = std::max(best, s.cum);
  for (int go = 0; s.nh > 7 && go < 20; go++) { int w = worst(s); int c = s.hand[w]; drop(s, w); bury(s, c); }
  if (trace) { printf("   %d damage, %d in total, %d if they'd gone all in\n", s.cum - start, s.cum, best); show(s, "end"); }
  left_n = s.nm; std::copy(s.m, s.m + s.nm, left_m);
  s.nm = 0; if (s.dd) s.dd = 2;
  return best;
}

/* ------------------------------------------------------------------------------------------ dealing hands */
/* Post-board guesses against Doomsday: these come out, and these come in. */
static const struct { int deck, card, n; } BOARD[] = {
  {0, Galvanic_Discharge, -2}, {0, Static_Prison, -2}, {0, Thoughtseize, 4},
  {1, Fatal_Push, -4}, {1, Force_of_Negation, 2}, {1, Orcish_Bowmasters, 2},   /* always both Forces of Negation (Liam). Psychic Frog only sometimes: FROG */
  {2, Sink_into_Stupor, -1}, {2, Stock_Up, -1}, {2, Force_of_Negation, 2},
  {3, Kozileks_Command, -4}, {3, Devourer_of_Destiny, -2}, {3, Chalice_of_the_Void, 4}, {3, Disruptor_Flute, 2},
  {4, Fatal_Push, -4}, {4, Bloodchiefs_Thirst, -1}, {4, Treasure_Cruise, -2}, {4, Force_of_Negation, 2}, {4, Stern_Scolding, 4}, {4, Thoughtseize, 1},
  {5, The_One_Ring, -4}, {5, Pinnacle_Monk, -1}, {5, Disruptor_Flute, 3}, {5, Faerie_Macabre, 2},
  {6, Pyrokinesis, -4}, {6, Illuminating_Lash, -1}, {6, Molten_Collapse, -1}, {6, Flusterstorm, 1}, {6, Spell_Pierce, 1}, {6, Thoughtseize, 2}, {6, Ghost_Vacuum, 2},
  {7, Swords_to_Plowshares, -4}, {7, Prismatic_Ending, -2}, {7, Treasure_Cruise, -2}, {7, Force_of_Negation, 2}, {7, Harbinger_of_the_Seas, 3}, {7, Stern_Scolding, 3},
  {8, Swords_to_Plowshares, -4}, {8, Fragment_Reality, -1}, {8, Essence_Reliquary, -1}, {8, Containment_Priest, 3}, {8, Thalia_Guardian_of_Thraben, 3},
  {9, Legolass_Quick_Reflexes, -2}, {9, Springheart_Nantuko, -1}, {9, Bristly_Bill_Spine_Sower, -1}, {9, Once_Upon_a_Time, -3}, {9, Disruptor_Flute, 3}, {9, Endurance, 4},
  {10, Fatal_Push, -4}, {10, Wary_Zone_Guard, -4}, {10, The_One_Ring, -2}, {10, Disruptor_Flute, 4}, {10, Orcish_Bowmasters, 4}, {10, Thoughtseize, 2},
  {11, Fatal_Push, -4}, {11, Bloodchiefs_Thirst, -1}, {11, Sheoldreds_Edict, -1}, {11, Faerie_Macabre, 3}, {11, Mai_Scornful_Striker, 3},
  {12, Toxic_Deluge, -2}, {12, Once_Upon_a_Time, -2}, {12, Sowing_Mycospawn, -2}, {12, Disruptor_Flute, 2}, {12, Faerie_Macabre, 2}, {12, Veil_of_Summer, 2},
  {13, Sink_into_Stupor, -2}, {13, Krang_Master_Mind, -1}, {13, Drix_Interlacer, -4}, {13, Force_of_Negation, 4}, {13, Tormods_Crypt, 3},
  {14, Deathrite_Shaman, -4}, {14, Chrome_Mox, -1}, {14, Unearth, -1}, {14, Thoughtseize, 3}, {14, Consign_to_Memory, 2}, {14, Veil_of_Summer, 1},
  {15, Lithomantic_Barrage, -1}, {15, Treasure_Cruise, -2}, {15, Ponder, -2}, {15, Flusterstorm, 1}, {15, Spell_Pierce, 1}, {15, Harbinger_of_the_Seas, 3},
  {16, Fatal_Push, -2}, {16, Surgical_Extraction, 2},
  {17, Fatal_Push, -4}, {17, Duress, 2}, {17, Faerie_Macabre, 2},
  {18, Fatal_Push, -4}, {18, Inquisition_of_Kozilek, 2}, {18, Surgical_Extraction, 2},
  {19, The_One_Ring, -4}, {19, Sphere_of_Annihilation, -1}, {19, Faerie_Macabre, 2}, {19, Warping_Wail, 3},
  {20, Engineered_Explosives, -3}, {20, Harbinger_of_the_Seas, 3},
};
/* Dimir Reanimator brings in its three Psychic Frogs in one post-board game in four: "sometimes", but not most of them (Liam) */
static const int FROG_GAMES = 4; static const struct { int card, n; } FROG[] = {{Psychic_Frog, 3}, {Treasure_Cruise, -2}, {Ponder, -1}};
static int COPIES[NCARDS];
static void pick_deck() {
  memset(COPIES, 0, sizeof COPIES); const DeckList &d = DECKS[deck]; for (int i = 0; i < d.n; i++) COPIES[d.s[i].c] += d.s[i].main;
  if (post) for (auto &b : BOARD) if (b.deck == deck) COPIES[b.card] += b.n;
  int n = 0; for (int i = 0; i < NCARDS; i++) { if (COPIES[i] < 0) { fprintf(stderr, "fewer than none of %s\n", F[i].name); exit(1); } n += COPIES[i]; }
  if (n != 60) { fprintf(stderr, "%s has %d cards%s\n", d.name, n, post ? " post-board" : ""); exit(1); }
  see_you_coming();
}
/* Cheap removal: they don't need it for Oracle, but your Deathrite Shaman is a real pain for some decks, so they often leave some in (Liam).
 * BOARD takes it all out. In each post-board game they then leave none, about half or all of it in: 35%, 45% and 20% of the time, or 15%, 50%
 * and 35% for Dimir Reanimator, which an active Deathrite shuts off. Those numbers are guesses. ROOM is what stays in the sideboard, or comes
 * out, to make room for it, first card first. */
static const u16 KEEP[] = {Fatal_Push, Swords_to_Plowshares, Galvanic_Discharge, Pyrokinesis, Bloodchiefs_Thirst, Sheoldreds_Edict, Fragment_Reality};
static const struct { int deck, card, most; } ROOM[] = {
  {0, Thoughtseize, 2}, {1, Orcish_Bowmasters, 2}, {1, Treasure_Cruise, 2}, {1, Psychic_Frog, 2}, {4, Thoughtseize, 1}, {4, Stern_Scolding, 4},
  {6, Ghost_Vacuum, 2}, {6, Flusterstorm, 1}, {6, Spell_Pierce, 1}, {7, Stern_Scolding, 3}, {7, Harbinger_of_the_Seas, 1}, {8, Containment_Priest, 3}, {8, Thalia_Guardian_of_Thraben, 2},
  {10, Orcish_Bowmasters, 4}, {11, Faerie_Macabre, 3}, {11, Mai_Scornful_Striker, 3}, {16, Surgical_Extraction, 2}, {17, Faerie_Macabre, 2}, {17, Duress, 2},
  {18, Surgical_Extraction, 2}, {18, Inquisition_of_Kozilek, 2} };
static bool keeps(int c) { for (int k : KEEP) if (k == c) return true; return false; }
/* The 60 cards they play in one game */
static void this_game(int *n) {
  memcpy(n, COPIES, sizeof COPIES); if (!post) return;
  if (deck == 1 && !rnd(FROG_GAMES)) for (auto &f : FROG) n[f.card] += f.n;
  int cut = 0; for (auto &b : BOARD) if (b.deck == deck && b.n < 0 && keeps(b.card)) cut -= b.n;
  if (!cut) return;
  int r = rnd(100), some = r < (deck == 1 ? 15 : 35) ? 0 : r < (deck == 1 ? 65 : 80) ? 1 : 2, room = 0; if (!some) return;
  for (auto &b : BOARD) if (b.deck == deck && b.n < 0 && keeps(b.card)) { int k = some == 2 ? -b.n : (1 - b.n) / 2; n[b.card] += k; room += k; }
  for (auto &o : ROOM) if (o.deck == deck) { int k = std::min(room, std::min(o.most, n[o.card])); n[o.card] -= k; room -= k; }
  if (room) { fprintf(stderr, "no room for the removal in %s\n", DECKS[deck].name); exit(1); }
}
static void new_deck(S &s) { memset(&s, 0, sizeof s); s.life = 20; int n[NCARDS]; this_game(n);
  for (int c = 0; c < NCARDS; c++) for (int i = 0; i < n[c]; i++) s.lib[s.n++] = c; shuffle(s); }
/* Post-board they know you're on Doomsday, and can lose on turn two, so they mulligan for a hand that does something about it (Liam). Game 1
 * they don't: Lurrus makes you look like a fair deck.
 * - Decks with free counterspells want one they can cast. They ship a seven and a six without it, but always keep a five.
 * - The rest want hate they can cast by their second turn, or discard. They ship a seven and a six too, and one in four fives, but never a four.
 * - Strip Mine is as good as hate for Mardu Energy and Golgari Lands (Liam). For the rest, it isn't enough to keep a hand, and neither are
 *   Ragavan and cards that only hit the graveyard.
 * - Discard is hate, but on the draw Mardu Energy only keeps a hand for discard alone half the time: it can be too late (Liam).
 * - A combo deck also keeps a hand that can win first.
 * - A deck without Force of Will and with four or fewer such cards doesn't look for them: it wouldn't find one often enough. */
static const u16 COUNTERS[] = {Force_of_Will, Force_of_Negation, Daze, Spell_Pierce, Flusterstorm}, DISCARD[] = {Thoughtseize, Inquisition_of_Kozilek, Duress, Grief};
static const struct { u16 c; int mana; } HATE[] = {{Chalice_of_the_Void, 2}, {Blood_Moon, 3}, {Magus_of_the_Moon, 3}, {Thalia_Guardian_of_Thraben, 2}, {Anointed_Peacekeeper, 3}, {Disruptor_Flute, 2},
  {Thought_Knot_Seer, 4}, {Juggernaut_Peddler, 2}, {Mai_Scornful_Striker, 2}, {Warping_Wail, 2}, {Endurance, 3}};
static bool strips() { return deck == 0 || deck == 12; }
static bool is_hate(int c) { for (auto &h : HATE) if (h.c == c) return true; for (int d : DISCARD) if (d == c) return true; return c == Harbinger_of_the_Seas; }
static bool pitchable(const S &s, int c, int color) { int k = 0; for (int i = 0; i < s.nh; i++) k += (F[ID(s.hand[i])].color & color) != 0; return k >= (F[c].color & color ? 2 : 1); }
static bool counters(const S &s) {                           /* a hand (and lands) that could counter a turn-two Doomsday */
  bool blue = false, isle = false; for (int i = 0; i < s.nh; i++) { int c = ID(s.hand[i]); if (!is(c, LAND)) continue; blue |= F[c].mask & U; isle |= flag(c, FETCH) ? F[c].mask & U : F[c].kinds & U; }
  for (int i = 0; i < s.nl; i++) { int c = ID(s.land[i]); blue |= F[c].mask & U; isle |= F[c].kinds & U; }
  return (in_hand(s, Force_of_Will) && pitchable(s, Force_of_Will, U)) || (in_hand(s, Force_of_Negation) && pitchable(s, Force_of_Negation, U)) || (isle && in_hand(s, Daze)) || (blue && (in_hand(s, Spell_Pierce) || in_hand(s, Flusterstorm))); }
static int first = 0;                                       /* are they on the play? */
static bool answers(const S &s, bool discard = true) {                            /* an opening hand worth keeping against Doomsday */
  int l = 0, tomb = 0, mox = std::min(1, in_hand(s, Chrome_Mox)), rit = 0, m = mox ? ANY : 0; for (int i = 0; i < s.nh; i++) { int c = ID(s.hand[i]); if (is(c, LAND) || flag(c, MDFC)) l++, m |= F[c].mask; tomb += c == Ancient_Tomb || c == Eldrazi_Temple; }
  if (l && (m & B)) rit = 2 * std::min(1, in_hand(s, Dark_Ritual));
  int mana = std::min(l, 2) + std::min(tomb, 2) + mox + rit;
  if (looks == 1 && counters(s)) return true;
  if (discard) for (int c : DISCARD) if (in_hand(s, c) && ((l + mox && (m & B)) || (c == Grief && pitchable(s, c, B)))) return true;
  if (looks == 2 && strips() && in_hand(s, Strip_Mine)) return true;
  if (looks == 2) for (auto &h : HATE) if (in_hand(s, h.c) && (discard || h.c != Juggernaut_Peddler)) { if (h.c == Endurance && pitchable(s, h.c, G)) return true; bool ok = mana >= h.mana; for (int j = 0; j < F[h.c].np; j++) ok &= (F[h.c].pip[j] & m) != 0; if (ok) return true; }
  return false; }
static bool wins_first(const S &s) {
  if (deck == 1) return in_hand(s, Entomb) && in_hand(s, Reanimate);
  if (deck == 2) return (in_hand(s, Show_and_Tell) || in_hand(s, Sneak_Attack)) && (in_hand(s, Emrakul_the_Aeons_Torn) || in_hand(s, Atraxa_Grand_Unifier)) && (in_hand(s, Ancient_Tomb) || in_hand(s, Chrome_Mox));
  if (deck == 14) return in_hand(s, Doomsday) && in_hand(s, Dark_Ritual);
  if (deck == 20) return in_hand(s, Brain_Freeze) && in_hand(s, Underworld_Breach);
  return false; }
static void see_you_coming() {                               /* after pick_deck(): what they mulligan for */
  int free = COPIES[Force_of_Will] + COPIES[Force_of_Negation] + COPIES[Daze], n = 0; for (int c : DISCARD) n += COPIES[c]; if (free) for (int c : COUNTERS) n += COPIES[c]; else for (auto &h : HATE) n += COPIES[h.c]; if (!free && strips()) n += COPIES[Strip_Mine];
  looks = !post || getenv("NOMULL") || (n < 5 && !COPIES[Force_of_Will]) ? 0 : free ? 1 : 2; }
static bool keep(const S &s, int size) {
  bool ok = false;
  if (looks) { ok = (answers(s) && (deck != 0 || first || answers(s, false) || rnd(2))) || wins_first(s); if (size <= 4 || (size == 5 && (ok || looks == 1 || rnd(4)))) return true; if (!ok) return false; }
  if (size <= 5) return true;
  int l = 0, fast = 0, cheap = 0, plays = 0, colored = 0; for (int i = 0; i < s.nh; i++) { int c = ID(s.hand[i]); if (is(c, LAND)) { l++; colored += (F[c].mask & 31) != 0 || c == Eldrazi_Temple || c == Ancient_Tomb || c == Eye_of_Ugin; if (c == Ancient_Tomb || c == Eldrazi_Temple) fast++; } else if (flag(c, MDFC)) l++, colored++; if (c == Chrome_Mox || c == Dark_Ritual) fast++; }
  for (int i = 0; i < s.nh; i++) { int c = ID(s.hand[i]); if (is(c, LAND) || c == Chrome_Mox || c == Dark_Ritual || V[c] < 0.5) continue; if (F[c].mv <= l + fast + 1) plays++; if (F[c].mv <= 1) cheap++; }
  if (deck == 2) { int a = in_hand(s, Show_and_Tell) + in_hand(s, Sneak_Attack) + in_hand(s, Mystical_Tutor), b = in_hand(s, Emrakul_the_Aeons_Torn) + in_hand(s, Atraxa_Grand_Unifier), c = in_hand(s, Ponder) + in_hand(s, Brainstorm) + in_hand(s, Stock_Up); if (!(a && b) && !((a || b) && c)) return false; }
  if (deck == 14 && !(in_hand(s, Doomsday) || in_hand(s, Demonic_Tutor) || in_hand(s, Mystical_Tutor) || in_hand(s, Brainstorm) || in_hand(s, Ponder))) return false;
  if (deck == 1 && in_hand(s, Entomb) && in_hand(s, Reanimate)) plays++;
  return colored >= 1 && (plays >= 1 || ok) && l <= 5 && (l >= 2 || (l == 1 && (fast || cheap >= 2)));
}
static int least(const S &s) {                               /* the worst card that isn't the answer they kept the hand for */
  int w = -1; double v = 99; for (int i = 0; i < s.nh; i++) { double x = want(s, s.hand[i], 1); if (x >= v) continue; S u = s; drop(u, i); if (answers(u)) { v = x; w = i; } } return w < 0 ? worst(s) : w; }
static void open_hand(S &s) {
  for (int size = 7;; size--) { new_deck(s); draw(s, 7); s.draws = 0;
    if (keep(s, size)) { bool a = looks && answers(s); while (s.nh > size) { int w = looks && answers(s) ? least(s) : worst(s); u16 c = s.hand[w]; drop(s, w); s.lib[s.n++] = c; } s.kept = size; s.found = a; return; } }
}

/* What they end up keeping post-board, to check the mulligans: how big the hand is, and whether it has an answer. Then a few of them. */
static void opening_hands(long N) { for (first = 1; first >= 0; first--) {
  long size[8] = {0}, with[8] = {0}, none[8] = {0}; bool show = getenv("SHOW");
  for (long g = 0; g < N; g++) { S s; open_hand(s); bool a = answers(s), w = wins_first(s); size[s.nh]++; with[s.nh] += a; none[s.nh] += !a && !w;
    if (show && g < 12) { printf("%d%s:", s.nh, a ? "" : " (none)"); for (int i = 0; i < s.nh; i++) printf(" %s%s", F[ID(s.hand[i])].name, i + 1 < s.nh ? "," : ""); printf("\n"); } }
  long a = 0, n = 0; double mean = 0; for (int i = 4; i < 8; i++) { a += with[i]; n += size[i]; mean += i * (double)size[i] / N; }
  if (!show) { printf("%s,%s,%s,%.1f,%.1f,%.1f,%.1f,%.2f,%.1f\n", DECKS[deck].name, first ? "play" : "draw", looks == 1 ? "a free counterspell" : looks == 2 ? "hate" : "", 100. * size[7] / N, 100. * size[6] / N, 100. * size[5] / N, 100. * size[4] / N, mean, 100. * a / n); continue; }
  printf("%-20s looks for %-8s 7: %2.0f%%  6: %2.0f%%  5: %2.0f%%  4: %2.0f%%   %.2f cards   has one: %2.0f%%\n", DECKS[deck].name, looks == 1 ? "counters" : looks == 2 ? "hate" : "nothing", 100. * size[7] / N, 100. * size[6] / N, 100. * size[5] / N, 100. * size[4] / N, mean, 100. * a / n); } }

/* ------------------------------------------------------------------------------------------ what gets counted */
struct Cell { long n, hist[MAXT][MAXD]; double lands, hand, pow; };
static int board_power(const S &s) { int p = 0; for (int i = 0; i < s.np; i++) if (is(s.p[i].c, CREATURE)) p += power(s, i); return p; }
/* You'd say so if one of these was out: the game is about over. Counted apart. */
static bool bomb(const S &s) { return in_play(s, Atraxa_Grand_Unifier) || in_play(s, Emrakul_the_Aeons_Torn) || in_play(s, Omniscience) || in_play(s, T_Marit_Lage) || s.piled; }
static void resolve_doomsday(S &s) { s.dd = 1; s.cum = 0; }
static void follow(S &s, Cell **cells, int nc, int K) {
  for (int a = 0; a < answered; a++) { int b = -1; for (int i = 0; i < s.np; i++) if (is(s.p[i].c, CREATURE) && s.p[i].c != T_Bent_Land && (b < 0 || power(s, i) > power(s, b))) b = i; if (b >= 0) gone(s, b); }
  resolve_doomsday(s);
  for (int i = 0; i < nc; i++) { cells[i]->n++; cells[i]->lands += lands(s); cells[i]->hand += s.nh; cells[i]->pow += board_power(s); }
  int best = 0; for (int k = 0; k < K; k++) { if (s.cum < DEAD) best = std::max(best, turn(s, true)); int h = std::min(best, MAXD - 1); for (int i = 0; i < nc; i++) cells[i]->hist[k][h]++; }
}
static void out(const char *fam, const char *key, Cell *c, int K) {
  if (c->n < 400) return;
  for (int k = 0; k < K; k++) { printf("%s,%s,%ld,%d,%.2f,%.2f,%.2f", fam, key, c->n, k + 1, c->lands / c->n, c->hand / c->n, c->pow / c->n);
    long cum[MAXD + 1] = {0}; for (int d = MAXD - 1; d > 0; d--) cum[d] = cum[d + 1] + c->hist[k][d]; for (int d = 1; d <= 20; d++) printf(",%.4f", (double)cum[d] / c->n); printf("\n"); }
}
static bool over(const S &s) { return s.cum >= 18; }          /* you'd have been dead before you cast Doomsday */
/* A real game up to when Doomsday resolves. False if it ended first. */
static bool until(S &s, int t, int play) { first = play; open_hand(s); for (int j = 0; j < t; j++) { turn(s, !(j == 0 && play)); if (over(s)) return false; } return true; }

/* Set boards. The lands, graveyard, Moxes and so on come from real games with that many lands; the permanents that hurt you
 * are the ones in the scenario, with the counters and tokens they had in real games. */
static bool HURTS[NCARDS];
static double SEEN[NCARDS];
static void mark_hurts() { for (int c = 0; c < T_Spawn; c++) HURTS[c] = is(c, CREATURE); for (int c : {Cori_Steel_Cutter, Fable_of_the_Mirror_Breaker, Sneak_Attack, Wrenn_and_Six, Weapons_Manufacturing, Echoes_of_Eternity, Ghost_Lantern, Tezzeret_Cruel_Captain, Omniscience, Goblin_Bombardment}) HURTS[c] = true; }
static int source_of(int tok, const S &s) {
  switch (tok) { case T_Cat_Warrior: return Ajani_Nacatl_Pariah; case T_Cat: return Ocelot_Pride; case T_Army: return Orcish_Bowmasters; case T_Monk: return Cori_Steel_Cutter; case T_Goblin: case T_Reflection: return Fable_of_the_Mirror_Breaker; case T_Drone: return Pinnacle_Emissary; case T_Map: case Thieving_Magpie: return Landlore_Navigator;
    case T_Munitions: return Weapons_Manufacturing; case T_Bent_Land: return Badgermole_Cub; case T_Insect: return Springheart_Nantuko; case T_Spawn: return in_play(s, Glaring_Fleshraker) ? Glaring_Fleshraker : Basking_Broodscale; case T_Treasure: return in_play(s, Ragavan_Nimble_Pilferer) ? Ragavan_Nimble_Pilferer : Fable_of_the_Mirror_Breaker; }
  return -1; }
struct Seen { Perm self, tok[10]; int n; };
static S yards[5][2048]; static int nyards[5];
static Seen (*seen)[1024]; static int nseen[NCARDS];
static void real_games() {
  seen = (Seen(*)[1024])calloc(NCARDS, sizeof *seen); long games = 0; int h = hold, p = post; hold = 0; (void)p;
  for (long g = 0; g < 400000 && (nyards[1] < 2048 || nyards[2] < 2048 || nyards[3] < 2048 || nyards[4] < 2048 || g < 60000); g++) {
    S s; int t = 1 + rnd(4); if (!until(s, t, rnd(2)) || bomb(s)) continue; games++;
    int l = std::min(4, lands(s)); if (l >= 1 && nyards[l] < 2048) yards[l][nyards[l]++] = s;
    for (int i = 0; i < s.np; i++) { int c = s.p[i].c; if (!HURTS[c] || (at(s, c) != i)) continue; SEEN[c]++; if (nseen[c] >= 1024) continue;
      Seen &q = seen[c][nseen[c]++]; q.self = s.p[i]; q.n = 0; int many = in_play(s, c), k = 0; for (int j = 0; j < s.np; j++) if (source_of(s.p[j].c, s) == c && k++ % many == 0 && q.n < 10) q.tok[q.n++] = s.p[j]; } }
  for (int c = 0; c < NCARDS; c++) SEEN[c] /= games; hold = h; }
static bool set_board(const char *name, const int *cards, int l, int h, long M) {
  static Cell c1; memset(&c1, 0, sizeof c1); if (nyards[l] < 50) return false;
  for (long g = 0; g < M; g++) { const S &y = yards[l][rnd(nyards[l])]; S s = y; int left[NCARDS]; this_game(left);
    s.np = s.nh = 0; s.top = 0; s.n = 0; s.nm = 0; s.life = std::max(12, y.life);
    for (int i = 0; i < y.np; i++) { int c = y.p[i].c; if (HURTS[c] || source_of(c, y) >= 0) continue; if (c < T_Spawn) left[c]--; s.p[s.np++] = y.p[i]; }
    for (int i = 0; i < y.nl; i++) left[ID(y.land[i])]--; for (int i = 0; i < y.ngy; i++) left[ID(y.gy[i])]--;
    for (int i = 0; cards[i] >= 0; i++) { int c = cards[i]; if (c < T_Spawn) left[c]--; Seen q; if (nseen[c]) q = seen[c][rnd(nseen[c])]; else { q.self = {(u16)c, (int8_t)(c == Moonshadow ? -3 : c == Arcbound_Ravager ? 1 : 0), 0, 0, 0, 0}; q.n = 0; }
      q.self.sick = q.self.tap = q.self.tmp = 0; s.p[s.np++] = q.self; for (int j = 0; j < q.n && s.np < 43; j++) { q.tok[j].tap = q.tok[j].sick = q.tok[j].tmp = 0; int a = at(s, T_Army); if (q.tok[j].c == T_Army && a >= 0) { s.p[a].n += q.tok[j].n; continue; } s.p[s.np++] = q.tok[j]; } }
    /* a card can be both on this board and in that graveyard: take it out of the graveyard */
    for (int c = 0; c < T_Spawn; c++) while (left[c] < 0) { bool did = false; for (int i = 0; i < s.ngy; i++) if (ID(s.gy[i]) == c) { unbury(s, i); did = true; break; } left[c]++; if (!did) break; }
    for (int c = 0; c < T_Spawn; c++) for (int i = 0; i < left[c]; i++) s.lib[s.n++] = c;
    shuffle(s); draw(s, h); s.piled = s.walker = 0;
    Cell *c[1] = {&c1}; int a = answered; answered = 0; follow(s, c, 1, 3); answered = a; }
  char key[200]; const char *v = hold ? " holds_removal" : post ? " post" : ""; sprintf(key, "%s lands=%d hand=%d%s", name, l, h, v); out(hold || post ? "board_variant" : "board", key, &c1, 3); return true;
}
static void boards(long N) {
  real_games(); int all[12], n = 0; static int by[NCARDS]; int k = 0; for (int c = 0; c < T_Spawn; c++) if (HURTS[c] && COPIES[c] && (is(c, CREATURE) || SEEN[c] >= 0.005) && c != Thassas_Oracle && c != Craterhoof_Behemoth) by[k++] = c;
  if (deck == 12) by[k++] = T_Marit_Lage;
  std::sort(by, by + k, [](int a, int b) { return SEEN[a] > SEEN[b]; }); n = std::min(k, 14); for (int i = 0; i < n; i++) { all[i] = by[i]; fprintf(stderr, "%s %.1f%%, ", F[by[i]].name, 100 * SEEN[by[i]]); } fprintf(stderr, "\n");
  int trio = std::min(n, 9); while (trio > 3 && SEEN[all[trio - 1]] < 0.03) trio--;
  char nm[160]; for (int v = only_post ? 2 : 0; v < 3 - only_g1; v++) { hold = v == 1; post = v == 2; if (hold && !HOLD) continue; pick_deck();
    for (int l = 1; l <= 4; l++) for (int a = -1; a < n; a++) for (int b = a; b < n; b++) for (int c = b; c < n; c++) {
      if ((a < 0 && b < 0 && c < 0 && false)) continue; int e[4] = {-1, -1, -1, -1}, m = 0; int x[3] = {a, b, c}; bool ok = true; for (int i = 0; i < 3; i++) if (x[i] >= 0) { if (m && e[m - 1] == all[x[i]] && flag(all[x[i]], LEGEND)) ok = false; e[m++] = all[x[i]]; }
      if (!ok || (m == 3 && (c >= trio || v)) || (v && m == 2 && c >= trio)) continue; for (int i = 0; i < m; i++) { int q = 0; for (int j = 0; j < m; j++) q += e[j] == e[i]; if (e[i] < T_Spawn && q > std::min(2, COPIES[e[i]])) ok = false; } if (!ok) continue;
      if (!m) sprintf(nm, "nothing"); else { nm[0] = 0; for (int i = 0; i < m; i++) { if (i) strcat(nm, " + "); strcat(nm, F[e[i]].name); } for (char *q = nm; *q; q++) if (*q == ',') *q = ';'; }
      set_board(nm, e, l, 4, N); if (!v && m < 2) { set_board(nm, e, l, 2, N); set_board(nm, e, l, 6, N); } } }
  hold = post = 0; pick_deck();
}

static void games(long N) {
  static Cell all_, bomb_, byl[5], bylp[5][13], bylh[5][8], bylk[5][8][2]; const int K = 4; char key[160];
  for (post = only_post; post < 2 - only_g1; post++) for (hold = 0; hold < 2; hold++) { pick_deck(); if (hold && !HOLD) continue;
    for (int play = 0; play < 2; play++) for (int t = 0; t <= 4; t++) {
      memset(&all_, 0, sizeof all_); memset(&bomb_, 0, sizeof bomb_); memset(byl, 0, sizeof byl); memset(bylp, 0, sizeof bylp); memset(bylh, 0, sizeof bylh); memset(bylk, 0, sizeof bylk); bool detail = post == only_post && !hold; long M = N, ended = 0;
      for (long g = 0; g < M; g++) { S s; if (!until(s, t, play)) { ended++; continue; }
        int p = std::min(12, board_power(s)), l = std::min(4, lands(s)), h = std::min(7, s.nh); if (bomb(s)) { Cell *c[1] = {&bomb_}; follow(s, c, 1, K); continue; }
        Cell *c[5] = {&all_, &byl[l], &bylp[l][p], &bylh[l][h], &bylk[l][s.kept][s.found]}; follow(s, c, detail ? only_post ? 5 : 4 : 2, K); }
      const char *pd = play ? "play" : "draw", *pol = hold ? "holds_removal" : "taps_out", *g1 = post ? "post" : "g1", *also = only_post ? " post" : "";
      sprintf(key, "t=%d %s %s %s", t, pd, pol, g1); out("game", key, &all_, K); out("game_bomb_out", key, &bomb_, K); for (int l = 0; l < 5; l++) { char k2[200]; sprintf(k2, "%s lands=%d", key, l); out("game_lands", k2, &byl[l], K); } if (detail) printf("game_over,%s,%ld,0,0,0,%.4f%s\n", key, M, (double)ended / M, ",,,,,,,,,,,,,,,,,,,,"); if (!detail) continue;
      for (int l = 0; l < 5; l++) { for (int p = 0; p < 13; p++) { sprintf(key, "t=%d %s lands=%d power=%d%s", t, pd, l, p, also); out("game_lands_power", key, &bylp[l][p], K); }
        if (only_post) for (int q = 4; q < 8; q++) for (int f = 0; f < 2; f++) { sprintf(key, "t=%d %s lands=%d kept=%d %s post", t, pd, l, q, f ? "found" : "missed"); out("game_lands_kept", key, &bylk[l][q][f], K); }
        for (int h = 0; h < 8; h++) { sprintf(key, "t=%d %s lands=%d hand=%d%s", t, pd, l, h, also); out("game_lands_hand", key, &bylh[l][h], K); } } } }
  post = hold = 0; pick_deck(); if (only_post) return;
  for (int v = 1; v <= 2; v++) for (int play = 0; play < 2; play++) for (int t = 1; t <= 4; t++) { memset(&all_, 0, sizeof all_);
    memset(byl, 0, sizeof byl); for (long g = 0; g < N; g++) { S s; answered = 0; if (!until(s, t, play) || bomb(s)) continue; answered = v; Cell *c[2] = {&all_, &byl[std::min(4, lands(s))]}; follow(s, c, 2, K); } answered = 0;
    sprintf(key, "t=%d %s %s", t, play ? "play" : "draw", v == 1 ? "best creature answered" : "best two answered"); out("game_answered", key, &all_, K); for (int l = 0; l < 5; l++) { char k2[200]; sprintf(k2, "%s lands=%d", key, l); out("game_lands_answered", k2, &byl[l], K); } }
}

/* ------------------------------------------------------------------------------------------ which cards they have for you
 * Normal games until Doomsday resolves. Then: what they could use on you now (0 turns), and after each turn you give them.
 * Cards they'd play on their own turn count once they've had one chance at it. The rest have to be in hand on the last of
 * those turns, with what they need. A permanent that's already in play isn't counted: you'd see it, and those games are left out.
 * The "late" columns only count games where they had nothing to stop Doomsday itself with. */
static int colors_now(const S &s) { int m = 0; for (int i = 0; i < s.nl; i++) { m |= F[ID(s.land[i])].mask | (s.land[i] & NEW ? U : 0); if (ID(s.land[i]) == Yavimaya_Cradle_of_Growth) m |= G; if (ID(s.land[i]) == Urborg_Tomb_of_Yawgmoth) m |= B; } for (int i = 0; i < s.np; i++) if (s.p[i].c == Chrome_Mox) m |= s.p[i].x; else if (s.p[i].c == Mox_Opal) m |= ANY; return m; }
static int mana_now(const S &s) { int k = lands(s) + in_lands(s, Ancient_Tomb); for (int i = 0; i < s.np; i++) k += s.p[i].c == Chrome_Mox || (s.p[i].c == Mox_Opal && artifacts(s) >= 3); return k; }
static bool holding(const S &s, const Threat &t) {
  for (int i = 0; i < t.n; i++) { int c = t.w[i].c; if (!in_hand(s, c)) continue; if (t.w[i].pitch && pitchable(s, c, t.w[i].pitch)) return true; if (t.w[i].pitch && !t.w[i].cost) continue;
    if (c == Daze) { for (int j = 0; j < s.nl; j++) if (F[ID(s.land[j])].kinds & U || s.land[j] & NEW) return true; continue; }
    if (t.w[i].cost) { int m = colors_now(s); bool ok = mana_now(s) >= t.w[i].cost; for (int j = 0; j < F[c].np && F[c].mv <= t.w[i].cost; j++) ok &= (F[c].pip[j] & m) != 0; if (!ok) continue; }
    return true; }
  return false;
}
static bool could_cast(const S &s, const Threat &t) {         /* on their own turn, after the draw and the land drop */
  for (int i = 0; i < t.n; i++) { int c = t.w[i].c; if (!in_hand(s, c)) continue; if (c == Strip_Mine) return true; if (t.w[i].pitch) { if (pitchable(s, c, t.w[i].pitch)) return true; }
    Opt o = {(u16)c, (u16)(c == Ragavan_Nimble_Pilferer ? ALT : NORMAL)}; Pip p[24]; u8 use[24]; int m = cost(s, o, p, 0); if (m < 0) continue; if (!m || payable(s.m, s.nm, p, m, use)) return true;
    if (in_hand(s, Dark_Ritual)) { S u = s; if (pay_for(u, B, 0)) { ritual(u); if (payable(u.m, u.nm, p, m, use)) return true; } }
    if (in_hand(s, Chrome_Mox)) for (int j = 0; j < s.nh; j++) { int k = ID(s.hand[j]); if (k == c || is(k, LAND | ARTIFACT) || !F[k].color) continue; S u = s; mox(u, k); if (payable(u.m, u.nm, p, m, use)) return true; } }
  return false;
}
static void cards(long N) {
  int th[NTHREATS], nt = 0; for (int i = 0; i < NTHREATS; i++) { bool has = false; for (int p2 = 0; p2 < 2; p2++) { post = p2; pick_deck(); for (int j = 0; j < THREATS[i].n; j++) has |= COPIES[THREATS[i].w[j].c] > 0; } if (has) th[nt++] = i; }
  printf("turns_had,post,strips_early,lands,hand,%sturns_given,games,late_games", only_post ? "kept," : ""); for (int i = 0; i < nt; i++) printf(strchr(THREATS[th[i]].name, ',') ? ",\"%s\"" : ",%s", THREATS[th[i]].name); for (int i = 0; i < nt; i++) if (stops_doomsday(THREATS[th[i]].name)) printf(",%s late", THREATS[th[i]].name); printf("\n");
  struct Have { long n[NTHREATS], yes[4][NTHREATS], late, lateyes[4][NTHREATS], games; }; static Have h[5][17];                                      /* by lands, then by cards in hand (8: all of them) or by the cards they kept (9 and up) */
  for (post = only_post; post < 2 - only_g1; post++) { pick_deck(); digs = COPIES[Force_of_Will] + COPIES[Force_of_Negation] + COPIES[Daze] > 0 && !getenv("NODIG"); for (int was = 0; was < 2; was++) for (int t = 0; t <= 4; t++) {
    memset(h, 0, sizeof h);
    for (long g = 0; g < N; g++) { S s; early = was; bool ok = until(s, t, t ? g & 1 : 0); early = 0; if (!ok || bomb(s)) continue;
      const int nx = only_post ? 3 : 2; Have *x_[3] = {&h[std::min(4, lands(s))][8], &h[std::min(4, lands(s))][std::min(7, s.nh)], &h[std::min(4, lands(s))][9 + s.kept]}; std::vector<Have *> x(x_, x_ + nx); bool shown[NTHREATS], yes[NTHREATS] = {false}, late = true;
      for (int i = 0; i < nt; i++) { const Threat &T = THREATS[th[i]]; shown[i] = false; if (!T.held) for (int j = 0; j < T.n; j++) shown[i] |= !is(T.w[j].c, LAND | INSTANT | SORCERY) && T.w[j].c != Grief && T.w[j].c != Thought_Knot_Seer && T.w[j].c != Juggernaut_Peddler && in_play(s, T.w[j].c); if (T.held) yes[i] = holding(s, T); if (yes[i] && stops_doomsday(T.name)) late = false; }
      resolve_doomsday(s); for (Have *q : x) { q->games++; q->late += late; for (int i = 0; i < nt; i++) q->n[i] += !shown[i]; }
      for (int k = 0; k < 4; k++) {
        if (k) { S u = s; int d0 = s.disc; u.turn++; for (int i = 0; i < u.np; i++) u.p[i].tap = u.p[i].sick = 0; draw(u, u.bauble); u.bauble = 0; draw(u); { int i = at(u, The_One_Ring); if (i >= 0) { u.p[i].n++; draw(u, u.p[i].n); } } untap_mana(u);
          for (int i = 0; i < nt; i++) if (THREATS[th[i]].held == 0 && !strcmp(THREATS[th[i]].name, "Strip Mine")) yes[i] |= in_hand(u, Strip_Mine) > 0;
          play_land(u); for (int i = 0; i < nt; i++) { const Threat &T = THREATS[th[i]]; if (!T.held) yes[i] |= could_cast(u, T); }
          if (s.cum < DEAD) turn(s, true);
          for (int i = 0; i < nt; i++) { const Threat &T = THREATS[th[i]]; if (T.held) yes[i] = holding(s, T); else { if (!strcmp(T.name, "Discard")) yes[i] |= s.disc > d0; else for (int j = 0; j < T.n; j++) yes[i] |= !is(T.w[j].c, LAND) && in_play(s, T.w[j].c); } } }
        for (Have *q : x) for (int i = 0; i < nt; i++) { if (!shown[i]) q->yes[k][i] += yes[i]; if (late) q->lateyes[k][i] += yes[i]; } } }
    for (int l = 0; l < 5; l++) for (int a : {8, 7, 6, 5, 4, 3, 2, 1, 0, 16, 15, 14, 13}) if (h[l][a].games >= 400 && !(was && a != 8)) for (int k = 0; k < 4; k++) { Have &q = h[l][a]; printf("%d,%d,%d,%d,%s,", t, post, was, l, a >= 8 ? "all" : (const char *[]){"0", "1", "2", "3", "4", "5", "6", "7"}[a]); if (only_post) { if (a > 8) printf("%d,", a - 9); else printf("all,"); } printf("%d,%ld,%ld", k, q.games, q.late);
      for (int i = 0; i < nt; i++) printf(",%.4f", q.n[i] ? (double)q.yes[k][i] / q.n[i] : 0.0); for (int i = 0; i < nt; i++) if (stops_doomsday(THREATS[th[i]].name)) printf(",%.4f", q.late ? (double)q.lateyes[k][i] / q.late : 0.0); printf("\n"); } } }
  post = early = 0; digs = false; pick_deck();
}

/* ------------------------------------------------------------------------------------------ mana left for removal
 * After a turn spent killing you as fast as they can, how often can they still cast the removal they're holding? Only games where they
 * hold some, that they'd have the lands for. */
static bool still_open(const S &s, const Threat &t) {
  for (int i = 0; i < t.n; i++) { int c = t.w[i].c; if (!in_hand(s, c)) continue; if (t.w[i].pitch && pitchable(s, c, t.w[i].pitch)) return true; if (t.w[i].pitch && !t.w[i].cost) continue; if (!t.w[i].cost) return true;
    if (F[c].mv > t.w[i].cost) { int k = 0; for (int j = 0; j < left_n; j++) k += left_m[j].kind != K_FLOAT; if (k >= t.w[i].cost) return true; continue; }   /* Dismember, for life */
    Pip p[24]; u8 use[24]; Opt o = {(u16)c, NORMAL}; int m = cost(s, o, p, 0); if (m >= 0 && payable(left_m, left_n, p, m, use)) return true; }
  return false;
}
static void open_job(long N) {
  static const char *REMOVAL[] = {"Kill", "Exile", "Bounce"}; static const int WHEN[] = {1, 1, 1, 1, 2, 2, 2, 2, 2, 2, 2, 3, 3, 3, 3, 3, 3, 4, 4, 4};    /* the same as in weights.py */
  static long have[3][5][4], open[3][5][4];
  if (only_post) { post = 1; pick_deck(); }
  for (long g = 0; g < N; g++) { S s; int t = g % 9 ? WHEN[rnd(20)] : 0; if (!until(s, t, t ? g & 1 : 0) || bomb(s)) continue;
    int l = std::min(4, lands(s)); if ((t == 0) != (l == 0)) continue; resolve_doomsday(s);
    for (int k = 1; k < 4; k++) { if (s.cum >= DEAD) break; left_n = 0; turn(s, true);
      for (int r = 0; r < 3; r++) for (const Threat &T : THREATS) if (!strcmp(T.name, REMOVAL[r]) && holding(s, T)) { have[r][l][k]++; open[r][l][k] += still_open(s, T); } } }
  printf("threat,lands,turns_given,games,open\n");
  for (int r = 0; r < 3; r++) for (int l = 0; l < 5; l++) for (int k = 1; k < 4; k++) if (have[r][l][k]) printf("%s,%d,%d,%ld,%.4f\n", REMOVAL[r], l, k, have[r][l][k], (double)open[r][l][k] / have[r][l][k]);
}

/* ------------------------------------------------------------------------------------------ holding an Oracle against Show and Tell
 * With an Oracle in hand and few enough cards left, their Show and Tell wins you the game. How often do they still kill you if they
 * can't cast it for the last 0, 1, ... of the turns you give them? In percent, at 4, 6, 8 and 11 life. */
static void show_job(long N) {
  printf("lands,turns_given,dead_for_the_last,games,life4,life6,life8,life11\n");
  for (int l = 1; l <= 3; l++) for (int K = 1; K <= 3; K++) for (int j = 0; j <= K; j++) { long n = 0, d[4] = {0}; static const int L[4] = {4, 6, 8, 11};
    for (long g = 0; n < N && g < N * 60; g++) { S s; noshow = 99; if (!until(s, 1 + g % 3, g / 3 & 1) || bomb(s) || std::min(3, lands(s)) != l) continue;
      resolve_doomsday(s); noshow = s.turn + 1 + K - j; int best = 0; for (int k = 0; k < K; k++) if (s.cum < DEAD) best = std::max(best, turn(s, true)); n++; for (int v = 0; v < 4; v++) d[v] += best >= L[v]; }
    if (n) printf("%d,%d,%d,%ld,%.1f,%.1f,%.1f,%.1f\n", l, K, j, n, 100. * d[0] / n, 100. * d[1] / n, 100. * d[2] / n, 100. * d[3] / n); }
  noshow = 99;
}

/* ------------------------------------------------------------------------------------------ Thought Scour aimed at them
 * Two more cards in their graveyard once Doomsday has resolved. How much more often do they kill you, and how much more often do they have
 * Force of Will, Daze and so on? The same games with and without it. The two cards come off the bottom of their library: that's just as
 * random, and it leaves what they draw alone. In percent, at 4, 6, 8 and 11 life. */
static void mill_two(S &s) {                                 /* both at once, so Moonshadow only loses one counter */
  int8_t was[44]; for (int i = 0; i < s.np; i++) was[i] = s.p[i].n;
  for (int j = 0; j < 2 && s.n > s.top; j++) bury(s, s.lib[--s.n]);
  for (int i = 0; i < s.np; i++) if (s.p[i].c == Moonshadow) s.p[i].n = std::min<int>(s.p[i].n, was[i] + 1);
}
static void scour_job(long N) {
  int th[NTHREATS], nt = 0; for (int i = 0; i < NTHREATS; i++) { bool has = false; for (int p2 = 0; p2 < 2; p2++) { post = p2; pick_deck(); for (int j = 0; j < THREATS[i].n; j++) has |= COPIES[THREATS[i].w[j].c] > 0; } if (has && THREATS[i].held) th[nt++] = i; }
  printf("post,turns_given,games,life4,life6,life8,life11,milled4,milled6,milled8,milled11"); for (int i = 0; i < nt; i++) printf(",\"%s\",\"%s milled\"", THREATS[th[i]].name, THREATS[th[i]].name); printf("\n"); static const int L[4] = {4, 6, 8, 11};
  for (post = only_post; post < 2 - only_g1; post++) { pick_deck(); static long n, d[4][2][4], have[4][2][NTHREATS]; n = 0; memset(d, 0, sizeof d); memset(have, 0, sizeof have);
    for (long g = 0; n < N && g < N * 60; g++) { S s; if (!until(s, 1 + g % 3, g / 3 & 1) || bomb(s)) continue; resolve_doomsday(s); n++; uint64_t a = rs[0], b = rs[1];
      for (int v = 0; v < 2; v++) { S u = s; rs[0] = a; rs[1] = b; if (v) mill_two(u);
        int best = 0; for (int k = 0; k < 4; k++) { if (k && u.cum < DEAD) best = std::max(best, turn(u, true)); for (int x = 0; x < 4; x++) d[k][v][x] += best >= L[x]; for (int i = 0; i < nt; i++) have[k][v][i] += holding(u, THREATS[th[i]]); } } }
    for (int k = 0; k < 4; k++) { printf("%d,%d,%ld", post, k, n); for (int v = 0; v < 2; v++) for (int x = 0; x < 4; x++) printf(",%.2f", 100. * d[k][v][x] / n); for (int i = 0; i < nt; i++) printf(",%.2f,%.2f", 100. * have[k][0][i] / n, 100. * have[k][1][i] / n); printf("\n"); } }
  post = 0; pick_deck();
}

/* ------------------------------------------------------------------------------------------ how much each card is worth to them */
static void values() {
  for (int c = 0; c < NCARDS; c++) { const Fact &f = F[c]; V[c] = f.types & CREATURE ? 1.0 + 0.6 * f.pow + 0.25 * f.mv : f.types & LAND ? 0 : 1.0; PRIO[c] = 50; }
  static const struct { int c; double v; } SET[] = {
    {Brainstorm, 0.9}, {Ponder, 1.1}, {Consider, 0.8}, {Thought_Scour, 0.8}, {Stock_Up, 2.2}, {Treasure_Cruise, 2.6}, {Mystical_Tutor, 0.6}, {Demonic_Tutor, 2.2}, {Once_Upon_a_Time, 1.2}, {Malevolent_Rumble, 2.0}, {Anthropological_Mission, 2.4}, {Repeal, 0.2}, {Boomerang_Basics, 0.2},
    {Deathrite_Shaman, 2.4}, {Hydroponics_Architect, 1.7}, {Orcish_Bowmasters, 3.3}, {Psychic_Frog, 3.2}, {Tamiyo_Inquisitive_Student, 0.8}, {Dragons_Rage_Channeler, 2.4}, {Ragavan_Nimble_Pilferer, 2.6}, {Lightning_Bolt, 2.4}, {Illuminating_Lash, 2.6}, {Galvanic_Blast, 3.0}, {Cori_Steel_Cutter, 3.4}, {Mishras_Bauble, 0.5}, {Urzas_Bauble, 0.5},
    {Phelia_Exuberant_Shepherd, 2.9}, {Quantum_Riddler, 5.2}, {Chalice_of_the_Void, 3.6}, {The_One_Ring, 4.2}, {Vexing_Bauble, 0.9}, {Blood_Moon, 3.2}, {Magus_of_the_Moon, 3.4}, {Fable_of_the_Mirror_Breaker, 4.0}, {Broadside_Bombardiers, 4.2}, {Fury, 6.0}, {Pyrogoyf, 6.2}, {Hexing_Squelcher, 2.3}, {Pinnacle_Monk, 2.4},
    {Glaring_Fleshraker, 4.0}, {It_That_Heralds_the_End, 3.0}, {Eldrazi_Linebreaker, 4.4}, {Faceless_Agent, 3.4}, {Thought_Knot_Seer, 5.0}, {Sowing_Mycospawn, 4.4}, {Devourer_of_Destiny, 5.5}, {Sire_of_Seven_Deaths, 7.0}, {Echoes_of_Eternity, 4.5}, {Kozileks_Command, 1.5},
    {Grief, 3.4}, {Troll_of_Khazad_dum, 5.0}, {Barrowgoyf, 4.6}, {Nethergoyf, 2.8}, {Sheoldred_the_Apocalypse, 5.5}, {Dauthi_Voidwalker, 3.8}, {Moonshadow, 2.8}, {Super_Shredder, 3.0}, {Thoughtseize, 2.6}, {Inquisition_of_Kozilek, 2.4}, {Duress, 2.2}, {Wary_Zone_Guard, 3.8}, {Boggart_Trawler, 2.8}, {Atraxa_Grand_Unifier, 9.0}, {Emrakul_the_Aeons_Torn, 16.0},
    {Wrenn_and_Six, 3.0}, {Amped_Raptor, 3.8}, {Soul_Guide_Lantern, 0.5}, {Surgical_Extraction, 0}, {Sage_of_the_Skies, 3.6}, {Jennifer_Walters, 2.8}, {Anointed_Peacekeeper, 3.6}, {Haliya_Guided_by_Light, 3.4}, {Boromir_Warden_of_the_Tower, 3.4}, {Thalia_Heretic_Cathar, 3.4}, {Solitude, 4.0}, {The_Wandering_Rescuer, 5.6}, {Witch_Enchanter, 2.4}, {Essence_Reliquary, 0.2},
    {Deathrite_Shaman, 2.4}, {Delighted_Halfling, 2.3}, {Badgermole_Cub, 3.4}, {Nadu_Winged_Wisdom, 4.6}, {Bristly_Bill_Spine_Sower, 2.4}, {Springheart_Nantuko, 1.6}, {Icetill_Explorer, 4.0}, {Exploration, 2.0},
    {Ornithopter, 0.4}, {Arcbound_Ravager, 2.6}, {Kappa_Cannoneer, 6.5}, {Krang_Master_Mind, 5.5}, {Landlore_Navigator, 3.2}, {Pinnacle_Emissary, 4.0}, {Drix_Interlacer, 1.0}, {Weapons_Manufacturing, 2.6}, {Tezzeret_Cruel_Captain, 3.4}, {Basking_Broodscale, 2.4}, {Firdoch_Core, 2.0}, {Giants_Boulder, 0.6}, {Ghost_Lantern, 0.4},
    {Force_of_Will, 0}, {Daze, 0}, {Force_of_Negation, 0}, {Fatal_Push, 0.4}, {Swords_to_Plowshares, 0.4}, {Stifle, 0.4}, {Pyrokinesis, 0.1}, {Prismatic_Ending, 0.3}, {Fragment_Reality, 0.3}, {Bloodchiefs_Thirst, 0.2}, {Sheoldreds_Edict, 0.3}, {Molten_Collapse, 0.2}, {Lithomantic_Barrage, 0.1}, {Toxic_Deluge, 0.1}, {Sink_into_Stupor, 0.4}, {Shatterskull_Smashing, 0.1}, {Sundering_Eruption, 0.2}, {Chrome_Mox, 1.2}, {Mox_Opal, 1.6}, {Dark_Ritual, 1.5}, {Entomb, 1.0}, {Reanimate, 4.0}, {Experimental_Synthesizer, 0.8}, {Engineered_Explosives, 0.2}, {Underworld_Breach, 0.5}, {Legolass_Quick_Reflexes, 0.2}, {Ghost_Vacuum, 0.8}, {Tormods_Crypt, 0.3}, {Faerie_Macabre, 0}, {Endurance, 3.0}, {Harbinger_of_the_Seas, 3.4}, {Thalia_Guardian_of_Thraben, 3.4}, {Containment_Priest, 2.8}, {Disruptor_Flute, 2.8}, {Mai_Scornful_Striker, 2.8}, {Lurrus_of_the_Dream_Den, 2.5}, {Thassas_Oracle, 0}, {Narcomoeba, 0}, {Unearth, 0}, {Doomsday, 9}, {Sneak_Attack, 4}, {Show_and_Tell, 6}, {Omniscience, 8}, {Craterhoof_Behemoth, 9}, {Natural_Order, 6}, {Green_Suns_Zenith, 3}, {Brain_Freeze, 6}, {Lightning_Greaves, 2}, {Crop_Rotation, 2.6}, {Force_of_Vigor, 0}, {Consign_to_Memory, 0.3}, {Veil_of_Summer, 0.3}, {Stern_Scolding, 0.3}, {Spell_Pierce, 0.3}, {Flusterstorm, 0.3}, {Warping_Wail, 0.6}};
  static const struct { int c; double v; } MARDU[] = {{Ajani_Nacatl_Pariah, 4.2}, {Juggernaut_Peddler, 3.5}, {Guide_of_Souls, 2.3}, {Ocelot_Pride, 2.3}, {Goblin_Bombardment, 2.6}, {Galvanic_Discharge, 0.4}, {Static_Prison, 0.1}};
  for (auto &x : SET) V[x.c] = x.v; for (auto &x : MARDU) V[x.c] = x.v;
  /* Cards that disrupt you: real players cast these early whatever it does to their clock, so tune() leaves them alone */
  static const struct { int c; double v; } FIRST[] = {{Thoughtseize, 3.8}, {Inquisition_of_Kozilek, 3.7}, {Duress, 3.5}, {Chalice_of_the_Void, 5.5}, {Blood_Moon, 6.0}, {Magus_of_the_Moon, 5.9}, {Harbinger_of_the_Seas, 4.4},
    {Thalia_Guardian_of_Thraben, 4.4}, {Containment_Priest, 3.6}, {Anointed_Peacekeeper, 4.6}, {Dauthi_Voidwalker, 4.4}, {Disruptor_Flute, 3.6}, {Juggernaut_Peddler, 4.4}, {Soul_Guide_Lantern, 1.0}, {Ghost_Vacuum, 1.2}};
  for (auto &x : FIRST) V[x.c] = x.v;
  for (int c : {Cori_Steel_Cutter, Echoes_of_Eternity, It_That_Heralds_the_End, Glaring_Fleshraker, Weapons_Manufacturing, Pinnacle_Emissary, Drix_Interlacer, Dragons_Rage_Channeler, Exploration, Badgermole_Cub}) PRIO[c] = 10;
  PRIO[Guide_of_Souls] = 11; PRIO[Ocelot_Pride] = 12; PRIO[Goblin_Bombardment] = 13; PRIO[Glaring_Fleshraker] = 9; PRIO[Echoes_of_Eternity] = 8;
  for (int c : {Mishras_Bauble, Urzas_Bauble}) PRIO[c] = 15;
  for (int c : {Ponder, Brainstorm, Consider, Thought_Scour, Stock_Up, Treasure_Cruise, Once_Upon_a_Time, Malevolent_Rumble, Mystical_Tutor, Anthropological_Mission}) PRIO[c] = 20;
  PRIO[Demonic_Tutor] = 22; PRIO[Entomb] = 30; PRIO[Grief] = 31; PRIO[Troll_of_Khazad_dum] = 32; PRIO[Reanimate] = 60; PRIO[Quantum_Riddler] = 40; PRIO[Natural_Order] = 90; PRIO[Craterhoof_Behemoth] = 95; PRIO[Green_Suns_Zenith] = 85; PRIO[Brain_Freeze] = 95; PRIO[Sage_of_the_Skies] = 70; PRIO[Pyrogoyf] = 70; PRIO[The_Wandering_Rescuer] = 80; PRIO[Kappa_Cannoneer] = 14; PRIO[Krang_Master_Mind] = 45;
}
#include "tuned.h"
static double speed(long N, uint64_t seed) {                 /* how fast they kill you: the average chance over 4 to 12 life and one to three turns */
  rs[0] = seed * 0x9E3779B97F4A7C15ull + 1; rs[1] = seed ^ 0xD1B54A32D192ED03ull; for (int i = 0; i < 20; i++) rnd64(); double sum = 0; long n = 0;
  for (long g = 0; g < N; g++) { S s; if (!until(s, 1 + g % 3, g / 3 & 1)) { sum += 27; n++; continue; } resolve_doomsday(s); int best = 0; for (int k = 0; k < 3; k++) { if (s.cum < DEAD) best = std::max(best, turn(s, true)); sum += std::max(0, std::min(12, best) - 3); } n++; }
  return 100 * sum / n / 27; }
static void tune(long N) {                                    /* cards that disrupt you keep their value: real players cast them whatever it does to their clock */
  static const u16 fixed[] = {Thoughtseize, Inquisition_of_Kozilek, Duress, Grief, Chalice_of_the_Void, Blood_Moon, Magus_of_the_Moon, Thought_Knot_Seer, Dauthi_Voidwalker, Anointed_Peacekeeper, Juggernaut_Peddler, Harbinger_of_the_Seas};
  double now = speed(N, 1); fprintf(stderr, "%s: %.2f", DECKS[deck].name, now); double first = now;
  for (double step : {1.2, 0.6}) for (int round = 0; round < 2; round++) for (int i = 0; i < DECKS[deck].n; i++) { int c = DECKS[deck].s[i].c; if (!DECKS[deck].s[i].main || is(c, LAND) || std::find(fixed, fixed + sizeof fixed / sizeof *fixed, (u16)c) != fixed + sizeof fixed / sizeof *fixed) continue;
      for (double d : {step, -step}) { double old = V[c]; V[c] = std::max(0.0, old + d); if (V[c] == old) continue; double x = speed(N, 1); if (x > now + 0.12) { now = x; break; } V[c] = old; } }
  fprintf(stderr, " -> %.2f, on new games %.2f", now, speed(N, 2)); double tuned[NCARDS]; memcpy(tuned, V, sizeof V); values(); fprintf(stderr, " (was %.2f)\n", speed(N, 2)); (void)first;
  static char id[NCARDS][48]; for (int c = 0; c < NCARDS; c++) { int k = 0; bool gap = false; for (const char *q = F[c].name; *q && k < 46; q++) { unsigned char h = *q; if (h == '\'' || h == ',') continue; if (h >= 128) { if (h >= 0xC0) { if (gap) { id[c][k++] = '_'; gap = false; } id[c][k++] = 'u'; } continue; } if (isalnum(h)) { if (gap && k) id[c][k++] = '_'; gap = false; id[c][k++] = h; } else gap = true; } }
  for (int c = 0; c < NCARDS; c++) if (tuned[c] != V[c]) printf("  {%d, %s, %.1f},", deck, id[c], tuned[c]); printf("\n");
}

int main(int argc, char **argv) {
  if (argc < 4) { fprintf(stderr, "usage: clock DECK games|boards|cards|open|show|scour|hands|early|tune|watch N SEED [g1|post]\n"); return 1; }
  deck = -1; for (int i = 0; i < NDECKS; i++) if (!strcmp(DECKS[i].name, argv[1])) deck = i; if (deck < 0) { fprintf(stderr, "no deck called %s\n", argv[1]); return 1; }
  long N = atol(argv[3]); uint64_t seed = argc > 4 ? strtoull(argv[4], 0, 10) : 1; rs[0] = seed * 0x9E3779B97F4A7C15ull + 1; rs[1] = seed ^ 0xD1B54A32D192ED03ull; for (int i = 0; i < 20; i++) rnd64();
  only_post = argc > 5 && !strcmp(argv[5], "post"); only_g1 = argc > 5 && !strcmp(argv[5], "g1"); values(); mark_hurts(); post = 1; pick_deck(); post = 0; pick_deck();
  if (strcmp(argv[2], "tune")) for (auto &t : TUNED) if (t.deck == deck) V[t.card] = t.v;
  { int best = 0; for (int c : {Fatal_Push, Swords_to_Plowshares, Lightning_Bolt, Galvanic_Blast, Galvanic_Discharge}) if (COPIES[c] > best) { best = COPIES[c]; HOLD = c; } }
  if (!strcmp(argv[2], "tune")) { tune(N); return 0; }
  if (!strcmp(argv[2], "speed")) { printf("%.2f\n", speed(N, seed)); return 0; }
  if (!strcmp(argv[2], "early")) { for (int t = 1; t <= 3; t++) for (int play = 0; play < 2; play++) { long h[MAXD] = {0}, n = 0, dead = 0, out = 0; for (long g = 0; g < N; g++) { S s; if (!until(s, t, play)) { dead++; continue; } if (bomb(s)) { out++; continue; } h[std::min(MAXD - 1, s.cum)]++; n++; }
    printf("%s,%d,%s,%.4f,%.4f", DECKS[deck].name, t, play ? "first" : "second", (double)dead / N, (double)out / N); for (int i = 0; i < 18; i++) printf(",%.4f", (double)h[i] / n); printf("\n"); } return 0; }
  if (!strcmp(argv[2], "cards")) { cards(N); return 0; }
  if (!strcmp(argv[2], "show")) { show_job(N); return 0; }
  if (!strcmp(argv[2], "scour")) { scour_job(N); return 0; }
  if (!strcmp(argv[2], "open")) { open_job(N); return 0; }
  if (!strcmp(argv[2], "hands")) { post = 1; pick_deck(); opening_hands(N); return 0; }
  if (!strcmp(argv[2], "watch")) { if (getenv("POST")) { post = 1; pick_deck(); } for (long g = 0; g < N; g++) { S s; open_hand(s); trace = 1; printf("--- game %ld, on the draw\n", g + 1); for (int j = 0; j < 5; j++) { printf("  turn %d%s\n", j + 1, j == 2 ? " (Doomsday has resolved)" : ""); if (j == 2) resolve_doomsday(s); turn(s, true); if (s.cum >= DEAD) { printf("  WINS\n"); break; } } trace = 0; } return 0; }
  printf("family,scenario,games,turns,avg_lands,avg_hand,avg_power"); for (int d = 1; d <= 20; d++) printf(",ge%d", d); printf("\n");
  if (!strcmp(argv[2], "boards")) boards(N); else games(N);
}
