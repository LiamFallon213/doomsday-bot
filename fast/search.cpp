// The pile search, compiled. It follows doomsday_bot/engine.py move for move, in the same order: that file is the
// rules, and the names here match it, so read them side by side. tests/test_fast.py compares the two.
//
// What makes it fast is how a position is stored. Python keeps tuples of card names. Here a hand is a count of each
// card, three bits each, so a whole position is a handful of machine words that can be copied and hashed at once.
//
// No standard library: it builds for the web with nothing but clang (tools/build_fast.py).

typedef unsigned char u8;
typedef signed char i8;
typedef unsigned short u16;
typedef unsigned int u32;
typedef int i32;
typedef unsigned long long u64;

#include "tables.h"

#define EXPORT extern "C" __attribute__((visibility("default")))
#ifdef COVER  // a build that records which parts of the code run, for picking test boards (research/pick_boards.py)
#define INLINE inline
#else
#define INLINE inline __attribute__((always_inline))
#endif

template <class T> INLINE T max(T a, T b) { return a > b ? a : b; }
template <class T> INLINE T min(T a, T b) { return a < b ? a : b; }

// --- cards in no order: three bits for how many of each -------------------------------------------------
enum { PER = 21 };  // cards to a word
static constexpr u64 every(int width, int n) { u64 r = 0; for (int i = 0; i < n; i++) r |= 1ull << i * width; return r; }
static const u64 ONES = every(3, PER);  // the low bit of each count

struct Bag {
    u64 w[2];
    INLINE int count(int c) const { return w[c / PER] >> (c % PER * 3) & 7; }
    INLINE bool has(int c) const { return count(c) != 0; }
    INLINE void add(int c) { w[c / PER] += 1ull << (c % PER * 3); }
    INLINE void remove(int c) { w[c / PER] -= 1ull << (c % PER * 3); }
    INLINE void drop(int c) { w[c / PER] &= ~(7ull << (c % PER * 3)); }
    INLINE bool empty() const { return !(w[0] | w[1]); }
    INLINE u64 any(int i) const { return (w[i] | w[i] >> 1 | w[i] >> 2) & ONES; }
    int size() const {
        int n = 0;
        for (int i = 0; i < 2; i++) n += __builtin_popcountll(w[i] & ONES) + 2 * __builtin_popcountll(w[i] >> 1 & ONES) + 4 * __builtin_popcountll(w[i] >> 2 & ONES);
        return n;
    }
    // f(card) for each different card, in alphabetical order; true stops it
    template <class F> INLINE bool each(F f) const {
        for (int i = 0; i < 2; i++)
            for (u64 x = any(i); x; x &= x - 1)
                if (f(__builtin_ctzll(x) / 3 + i * PER)) return true;
        return false;
    }
};

enum Flag : u16 {
    MAIN = 1, UPKEEP = 2, ENDSTEP = 4, LANDDROP = 8, VEIL = 16, REVOLT = 32, CRYPT = 64, ONCE = 256, OPPCAST = 512,
    STRIP = 1024, STRIPHAND = 2048, RAGAVAN = 4096, WON = 8192,
    DRS = 16384,  // the top two bits count their Deathrite Shamans that could activate: not tapped, and not summoning sick
};
enum { LIB = 16 };

struct State {
    u8 lib[LIB];  // top first, zeros after the last card
    Bag hand, gy;
    u64 lands;    // for each land: how many untapped, how many tapped
    u64 mox;      // the same for each kind of Chrome Mox
    u32 live;     // cards they might have that this line still beats so far
    u32 theirs;   // their permanents that matter, two bits each
    u16 flags;
    u16 pool;     // floating mana: blue, black, green, four bits each
    u16 shaman;   // Deathrite Shamans that can tap (r), came down this turn (s), are tapped (t), three bits each
    u8 ln;        // cards in the library
    u8 held;      // the card the board shows in their hand, plus one
    i8 life, mana;
    u8 storm, devotion, spells, turn, ogy;
    u8 taken;     // life Ragavan has taken: see Checker.best_line
};
static_assert(sizeof(State) % 8 == 0);

#define IS(st, f) ((st).flags & (f))
INLINE bool controls(const State& s, int o) { return s.theirs >> (2 * o) & 3; }
INLINE int drs(const State& s) { return s.flags >> 14; }
INLINE void addTheirs(State& s, int o) { if ((s.theirs >> (2 * o) & 3) < 3) s.theirs += 1u << (2 * o); }
INLINE int untapped(u64 set, int i) { return set >> (6 * i) & 7; }
INLINE int tapped(u64 set, int i) { return set >> (6 * i + 3) & 7; }
static const u64 LOW6 = every(6, 10);  // the low bit of each group of six
static const u64 UNTAPPED = LOW6 * 7;
INLINE u64 untapAll(u64 set) { return (set & UNTAPPED) + (set >> 3 & UNTAPPED); }
INLINE int total3(u64 set, u64 ones) { return __builtin_popcountll(set & ones) + 2 * __builtin_popcountll(set >> 1 & ones) + 4 * __builtin_popcountll(set >> 2 & ones); }
INLINE int untappedCount(u64 set) { return total3(set, LOW6); }
INLINE int allCount(u64 set) { return total3(set, LOW6 | LOW6 << 3); }
enum { PU = 0, PB = 4, PG = 8 };
INLINE int poolSize(u16 p) { return (p & 15) + (p >> 4 & 15) + (p >> 8 & 15); }
enum { SR = 0, SS = 3, ST = 6 };
INLINE int sham(const State& s, int k) { return s.shaman >> k & 7; }

INLINE u64 word(const u8* p) { u64 v; __builtin_memcpy(&v, p, 8); return v; }
INLINE void putWord(u8* p, u64 v) { __builtin_memcpy(p, &v, 8); }

INLINE void dropTop(State& s, int n) {  // n < 8
    if (!n) return;
    u64 a = word(s.lib), b = word(s.lib + 8);
    a = a >> 8 * n | b << (64 - 8 * n);
    b >>= 8 * n;
    putWord(s.lib, a); putWord(s.lib + 8, b);
    s.ln -= n;
}
static void removeLib(State& s, int c) {  // the first copy from the top
    int i = 0;
    while (s.lib[i] != c || i >= s.ln) i++;
    for (; i + 1 < s.ln; i++) s.lib[i] = s.lib[i + 1];
    s.lib[--s.ln] = 0;
}
static void putOnTop(State& s, int c) {
    if (s.ln >= LIB) s.ln--;
    for (int i = s.ln; i > 0; i--) s.lib[i] = s.lib[i - 1];
    s.lib[0] = c;
    s.ln++;
}

// --- the board and what they might have ---------------------------------------------------------------------
struct Ctx {
    State start;  // with an empty library
    u32 chalice;
    bool moon, leyline;
    int maxSpells, last, maxTurn, oppLands, firstTurn, names;
    bool shamanComing;  // Deathrite Shaman in their hand: they cast it on their first turn, so it's ready on the next
    int oppHand;  // how many cards they hold, or -1 if the board doesn't say
    int heldCost, heldHard;  // what the card you know about costs them, and with nothing to exile to it
    u32 live;
    int cost[NT];
    double keeps[HORIZON + 1], keepsPaid[HORIZON + 1][PAID], gain[HORIZON + 1][HORIZON + 1], mostGain, scoured[HORIZON + 1][HORIZON + 1], chance[NT][TURNS][MANA], again[NT][TURNS][MANA][2];
};
enum { BREAKERS = 4 };
static Ctx boards[1 + BREAKERS];  // the board, and the same one with a card known to be in their hand (for the tie-break)
static Ctx* ctx = boards;

// --- positions and points where someone chooses ------------------------------------------------------------
enum Kind : u8 { END, YOU, OR, AND, SHUF, MAYBE };
// What the label of the move leading here says, as far as taste() and shortest() care
enum Tag : u8 { T_CRACK = 1, T_PAY2 = 2, T_PLAY = 4, T_ORACLE = 8, T_CAVERN = 16, T_SILENT = 32, T_THEM = 64 };  // T_THEM: Thought Scour aimed at them
struct Maybe;
struct Shuffle;
struct Node {
    Kind kind;
    u8 tag;
    u16 n;
    union { const State* st; Node* kids; const Maybe* mb; const Shuffle* sh; };
};
struct Shuffle { State base; u8 top, surveil; };  // the rest of the library is sorted; `top` goes back on top (255: nothing)
enum Build : u8 { B_TURN, B_ADVANCE, B_CAST, B_ORACLE, B_RESPONSE };
struct Ask { double p, hard, daze; u8 threat; bool more; };
struct Maybe { State st; Build build; u8 card, unc, black, target; int n; Ask asks[1]; };
static const Node LOSE = {END, 0, 0, {nullptr}};
enum { NONE = 255 };

// --- memory: everything about a position is dropped again once it's worked out ------------------------------
enum : u32 { ARENA = 24u << 20, MARGIN = 2u << 20 };
alignas(16) static u8 arena[ARENA];
static u32 used;
static bool tooBig, gaveUp, rushed;
template <class T> INLINE T* alloc(int n = 1) {
    used = (used + 7) & ~7u;
    if (used + sizeof(T) * n > ARENA) { tooBig = true; used = ARENA - MARGIN; }  // a step never needs this much: see room()
    T* p = (T*)(arena + used);
    used += sizeof(T) * n;
    return p;
}
INLINE bool room() { return used < ARENA - MARGIN; }

// --- the limits Checker.best_line() puts on a second look ----------------------------------------------------
enum { ANY_LIFE = -99, DETOUR = 20 };
static int low = ANY_LIFE;  // a line that leaves you at this much life or less doesn't count
static bool shun;           // and neither does one that aims Thought Scour at them
INLINE bool enoughLeft(const State& s) { return s.life + s.taken > low; }
INLINE Node you(const State& s) { State* p = alloc<State>(); *p = s; return {YOU, 0, 0, {p}}; }
INLINE Node silent(Node n) { n.tag |= T_SILENT; return n; }

struct Kids {  // a list of nodes being put together
    Node* a; int n, cap;
    Kids(int cap = 4) : a(alloc<Node>(cap)), n(0), cap(cap) {}
    void add(Node x) {
        if (n == cap) {
            Node* b = alloc<Node>(cap * 2);
            for (int i = 0; i < n; i++) b[i] = a[i];
            a = b; cap *= 2;
        }
        a[n++] = x;
    }
    Node done(Kind k) { Node r = {k, 0, (u16)n, {nullptr}}; r.kids = a; return r; }
};

// --- what's in effect ---------------------------------------------------------------------------------------
INLINE int moon(const State& s) {  // the color nonbasic lands make, or 0
    if (ctx->moon || controls(s, O_Magus_of_the_Moon) || controls(s, O_Blood_Moon)) return 8;
    return controls(s, O_Harbinger_of_the_Seas) ? 2 : 0;
}
INLINE int landTypes(const State& s, int li) {
    int m = moon(s);
    if (LKIND[li] != L_basic && m) return m == 8 ? 8 : 1;  // Mountain or Island
    return LTYPES[li];
}
INLINE bool exilesGy(const State& s) { return ctx->leyline || controls(s, O_Dauthi_Voidwalker); }
INLINE void toGy(State& s, int c) { if (!exilesGy(s)) s.gy.add(c); }

// --- small steps --------------------------------------------------------------------------------------------
static bool draw(State& s, int n, bool drawStep = false) {
    if (s.ln < n) return false;
    if (controls(s, O_Orcish_Bowmasters)) s.life -= n - drawStep;
    if (controls(s, O_Sheoldred_the_Apocalypse)) s.life -= 2 * (n - (drawStep && s.turn > ctx->firstTurn));
    for (int i = 0; i < n; i++) s.hand.add(s.lib[i]);
    dropTop(s, n);
    return s.life > 0;
}
static void mill(State& s, int n) {
    n = min(n, (int)s.ln);
    u8 cards[LIB];
    for (int i = 0; i < n; i++) cards[i] = s.lib[i];
    for (int i = n; i > 0; i -= 7) dropTop(s, min(i, 7));
    if (exilesGy(s)) return;
    for (int i = 0; i < n; i++) {
        if (cards[i] != C_Narcomoeba) s.gy.add(cards[i]);
        else if (!controls(s, O_Containment_Priest)) s.devotion += CDEV[C_Narcomoeba];
    }
}
// After a mill. Narcomoeba waits in your graveyard while its trigger is on the stack, so their Deathrite Shaman can exile it first.
static Node arrives(const State& before, const State& s) {
    if (s.devotion <= before.devotion || !drs(s) || s.mana < 1) return you(s);
    State g = s;
    g.devotion -= CDEV[C_Narcomoeba]; g.flags -= DRS; g.mana--;
    Kids k(2);
    k.add(you(g)); k.add(silent(you(s)));
    return k.done(AND);
}
static Node surveil(const State& s) {
    if (!s.ln) return you(s);
    Kids k(2);
    State m = s;
    mill(m, 1);
    k.add(arrives(s, m)); k.add(you(s));
    return k.done(OR);
}
static bool nextOrder(u8* a, int n) {
    int i = n - 2;
    while (i >= 0 && a[i] >= a[i + 1]) i--;
    if (i < 0) return false;
    int j = n - 1;
    while (a[j] <= a[i]) j--;
    u8 t = a[i]; a[i] = a[j]; a[j] = t;
    for (int l = i + 1, r = n - 1; l < r; l++, r--) { t = a[l]; a[l] = a[r]; a[r] = t; }
    return true;
}
static Node shuffled(const State& s, bool thenSurveil, int top = NONE) {
    State b = s;
    for (int i = 1; i < b.ln; i++)  // in order
        for (int j = i; j > 0 && b.lib[j - 1] > b.lib[j]; j--) { u8 t = b.lib[j]; b.lib[j] = b.lib[j - 1]; b.lib[j - 1] = t; }
    if (!b.ln || b.lib[0] == b.lib[b.ln - 1]) {
        if (top != NONE) putOnTop(b, top);
        return thenSurveil ? surveil(b) : you(b);
    }
    if (b.ln > 8) { tooBig = true; return LOSE; }
    Shuffle* h = alloc<Shuffle>();
    h->base = b; h->top = top; h->surveil = thenSurveil;
    Node r = {SHUF, 0, 0, {nullptr}};
    r.sh = h;
    return r;
}
// f(node, number) for each choice at an "or", an "and" or a shuffle; true stops it
template <class F> INLINE bool eachKid(const Node& n, F f) {
    if (n.kind != SHUF) {
        for (int i = 0; i < n.n; i++) if (f(n.kids[i], i)) return true;
        return false;
    }
    State s = n.sh->base;
    u8 order[LIB];
    int ln = s.ln, i = 0;
    for (int j = 0; j < ln; j++) order[j] = s.lib[j];
    do {
        u32 mark = used;
        State k = s;
        for (int j = 0; j < ln; j++) k.lib[j] = order[j];
        if (n.sh->top != NONE) putOnTop(k, n.sh->top);
        bool stop = f(silent(n.sh->surveil ? surveil(k) : you(k)), i++);
        used = mark;
        if (stop) return true;
    } while (nextOrder(order, ln));
    return false;
}

// --- paying for spells --------------------------------------------------------------------------------------
struct Purse { u64 lands, mox; Bag gy; u16 pool, shaman; u8 ogy; };
struct Paid { Purse p; bool unc; u8 black; };
struct Payer {
    enum { SEEN = 600, OUT = 128 };
    const u8* cost; int n; bool oracle; int moonColor; bool shamans;
    int nseen = 0, nout = 0;
    struct Seen { Purse p; u8 i, black; bool unc; } seen[SEEN];
    Paid out[OUT];

    static INLINE bool same(const Purse& a, const Purse& b) {
        return a.lands == b.lands && a.mox == b.mox && a.pool == b.pool && a.shaman == b.shaman && a.ogy == b.ogy && a.gy.w[0] == b.gy.w[0] && a.gy.w[1] == b.gy.w[1];
    }
    void rec(const Purse& p, int i, bool unc, int black) {
        for (int k = nseen - 1; k >= 0; k--)
            if (seen[k].i == i && seen[k].unc == unc && seen[k].black == black && same(seen[k].p, p)) return;
        if (nseen < SEEN) seen[nseen++] = {p, (u8)i, (u8)black, unc};
        if (i == n) {
            int b = min(black, 3);
            for (int k = 0; k < nout; k++) if (out[k].unc == unc && out[k].black == b && same(out[k].p, p)) return;
            if (nout < OUT) out[nout++] = {p, unc, (u8)b};
            return;
        }
        int pip = cost[i];
        static const struct { u8 shift, color; } FLOAT[3] = {{PB, 4}, {PG, 16}, {PU, 2}};
        for (auto& f : FLOAT)
            if ((p.pool >> f.shift & 15) && (pip & f.color)) {
                Purse q = p; q.pool -= 1 << f.shift;
                rec(q, i + 1, unc, black + (f.color == 4));
            }
        for (int l = 0; l < NL; l++) {
            if (!untapped(p.lands, l)) continue;
            int color = 0;
            bool named = false;
            if (moonColor && LKIND[l] != L_basic) color = moonColor & pip;
            else if (LKIND[l] == L_cavern && oracle) { color = pip & 31; named = true; }
            else for (int c = 0; c < 3 && !color; c++) color = LCOLORS[l][c] & pip;
            if (!color) continue;
            if (named) color = color & 1 ? 1 : color & 2 ? 2 : 4;  // tried as W, U, B...
            Purse q = p; q.lands += 7ull << 6 * l;  // one fewer untapped, one more tapped
            rec(q, i + 1, unc || named, black + (color == 4));
        }
        for (int m = 0; m < NM; m++) {
            if (!untapped(p.mox, m)) continue;
            int color = 0;
            for (int c = 0; c < 3 && !color; c++) color = MCOLORS[m][c] & pip;
            if (!color) continue;
            Purse q = p; q.mox += 7ull << 6 * m;
            rec(q, i + 1, unc, black + (color == 4));
        }
        if (shamans && (p.shaman >> SR & 7)) {
            int food = -1;
            if (!p.ogy) p.gy.each([&](int c) { if (CLAND[c] < 0) return false; food = c; return true; });
            static const u8 order[5] = {4, 2, 16, 8, 1};
            int color = 0;
            for (int c = 0; c < 5 && !color; c++) color = order[c] & pip;
            if ((p.ogy || food >= 0) && color) {
                Purse q = p; q.shaman += (1 << ST) - (1 << SR);
                if (q.ogy) q.ogy--; else q.gy.remove(food);
                rec(q, i + 1, unc, black + (color == 4));
            }
        }
    }
};
INLINE Purse purse(const State& s) { return {s.lands, s.mox, s.gy, s.pool, s.shaman, s.ogy}; }
INLINE State spend(const State& s, const Purse& p) {
    State r = s;
    r.lands = p.lands; r.mox = p.mox; r.gy = p.gy; r.pool = p.pool; r.shaman = p.shaman; r.ogy = p.ogy;
    return r;
}
// Every distinct way to pay: f(state, uncounterable, black spent), true stops it. Colored symbols come first in cost.
template <class F> static bool pay(const State& s, const u8* cost, int n, bool oracle, F f) {
    if (poolSize(s.pool) + untappedCount(s.lands) + untappedCount(s.mox) + sham(s, SR) < n) return false;
    if (!n) { State r = s; return f(r, false, 0); }
    u32 mark = used;
    Payer* y = alloc<Payer>();
    y->cost = cost; y->n = n; y->oracle = oracle; y->moonColor = moon(s); y->shamans = sham(s, SR) > 0; y->nseen = y->nout = 0;
    y->rec(purse(s), 0, false, 0);
    int k = y->nout;
    Paid* out = (Paid*)(arena + ((mark + 7) & ~7u));  // keep the answers, drop the working
    __builtin_memmove(out, y->out, sizeof(Paid) * k);
    used = (u32)((u8*)(out + k) - arena);
    for (int i = 0; i < k; i++)
        if (f(spend(s, out[i].p), out[i].unc, (int)out[i].black)) return true;
    return false;
}

static int delve(const Bag& gy, u8 out[2][8], int len[2]) {  // engine._delve_choices
    u8 plain[8]; int np = 0;
    gy.each([&](int c) { if (CKIND[c] != K_creature) for (int i = gy.count(c); i-- && np < 7;) plain[np++] = c; return np >= 7; });
    int all = np;
    for (int i = 0; i < np; i++) out[0][i] = out[1][i] = plain[i];
    gy.each([&](int c) { if (CKIND[c] == K_creature) for (int i = gy.count(c); i-- && all < 7;) out[1][all++] = c; return all >= 7; });
    for (int i = 1; i < all; i++) for (int j = i; j > 0 && out[1][j - 1] > out[1][j]; j--) { u8 t = out[1][j]; out[1][j] = out[1][j - 1]; out[1][j - 1] = t; }
    len[0] = np; len[1] = all;
    if (all == np) return 1;
    bool swap = false;  // tuples compare card by card, and a shorter one that matches so far comes first
    for (int i = 0;; i++) {
        if (i >= np) break;
        if (i >= all || out[1][i] < out[0][i]) { swap = true; break; }
        if (out[1][i] > out[0][i]) break;
    }
    if (swap) { for (int i = 0; i < 8; i++) { u8 t = out[0][i]; out[0][i] = out[1][i]; out[1][i] = t; } len[0] = all; len[1] = np; }
    return 2;
}

// Ways to pay for a spell in hand: f(state, uncounterable, black spent)
template <class F> static bool costs(const State& st, int card, F f) {
    u8 cost[16]; int n = CMV[card];
    for (int i = 0; i < n; i++) cost[i] = CPIPS[card][i];
    bool tax = controls(st, O_Thalia_Guardian_of_Thraben) && CKIND[card] != K_creature;
    if (tax) cost[n++] = 255;
    if (card == C_Thassas_Oracle) {
        if (controls(st, O_Disruptor_Flute)) for (int i = 0; i < 3; i++) cost[n++] = 255;
        if (controls(st, O_Anointed_Peacekeeper)) for (int i = 0; i < 2; i++) cost[n++] = 255;
    }
    State base = st;
    base.hand.remove(card);
    if (card == C_Treasure_Cruise) {
        u8 ex[2][8]; int len[2];
        int k = delve(st.gy, ex, len);
        for (int j = 0; j < k; j++) {
            State s = base;
            for (int i = 0; i < len[j]; i++) s.gy.remove(ex[j][i]);
            u8 c[16]; int m = 0;
            c[m++] = 2;
            for (int i = 0; i < max(0, 7 - len[j]) + tax; i++) c[m++] = 255;
            if (pay(s, c, m, false, f)) return true;
        }
        return false;
    }
    if (pay(base, cost, n, card == C_Thassas_Oracle, f)) return true;
    if (card == C_Force_of_Will && base.life > 1)
        if (base.hand.each([&](int c) {
                if (!CBLUE[c]) return false;
                State s = base;
                s.hand.remove(c); s.life--;
                return f(s, false, 0);
            })) return true;
    if (card == C_Daze)
        for (int l = 0; l < NL; l++) {
            if (!(landTypes(st, l) & 1)) continue;
            for (int t = 0; t < 2; t++) {
                if (!(t ? tapped(st.lands, l) : untapped(st.lands, l))) continue;
                State s = base;
                s.lands -= 1ull << (6 * l + 3 * t);
                s.hand.add(LCARD[l]);
                if (f(s, false, 0)) return true;
            }
        }
    return false;
}

// --- the opponent's answers ---------------------------------------------------------------------------------
static Node resolve(const State& st, int card, int black, int target);
static Node inResponse(const State& s);
static Node shown(const State& s);
static Node oracleTrigger(const State& s);
static Node winNow(const State& s);
static Node attacks(const State& s);

INLINE int turnsGiven(const State& s) { return s.turn - ctx->firstTurn + (IS(s, ENDSTEP) ? 1 : 0); }
INLINE bool canExile(const State& s) { return ctx->oppHand < 0 || ctx->oppHand + turnsGiven(s) >= 2; }  // another card, for a free Force of Will
INLINE int price(const State& s) { return canExile(s) ? ctx->heldCost : ctx->heldHard; }
static State bowmasters(const State& st) {  // it kills Narcomoeba if you have one, or hits you for 1
    State s = st;
    s.held = 0;
    s.mana = max(0, st.mana - price(st));
    addTheirs(s, O_Orcish_Bowmasters);
    if (s.devotion % 2) s.devotion--; else s.life--;
    return s;
}
INLINE bool draws(int card) {
    return card == C_Brainstorm || card == C_Ponder || card == C_Consider || card == C_Thought_Scour || card == C_Treasure_Cruise || card == C_Manamorphose;
}
static bool canCounter(const State& s, int held, int card) {
    int k = CKIND[card];
    if (held == T_Daze) return true;
    if (held == T_Force_of_Will) return s.mana >= 5 || canExile(s);
    if (held == T_Force_of_Negation) return k != K_creature && (s.mana >= 3 || (!IS(s, ENDSTEP) && canExile(s)));
    if (s.mana < 1) return false;
    if (held == T_Spell_Pierce) return k != K_creature;
    if (held == T_Flusterstorm) return k == K_instant || k == K_sorcery;
    if (held == T_Stern_Scolding) return card == C_Thassas_Oracle || card == C_Narcomoeba || card == C_Deathrite_Shaman;
    if (held == T_Consign_to_Memory) return card == C_Chrome_Mox;
    return false;
}
static State oppSpent(const State& st, int held, bool real) {
    State s = st;
    int cost = held == T_Spell_Pierce || held == T_Flusterstorm || held == T_Stern_Scolding || held == T_Stifle || held == T_Consign_to_Memory ? 1
             : held == T_Brain_Freeze ? 2 : held == T_Force_of_Will ? (canExile(st) ? 0 : 5) : held == T_Endurance ? (canExile(st) ? 0 : 3)
             : held == T_Force_of_Negation && (IS(st, ENDSTEP) || !canExile(st)) ? 3 : 0;
    if (real) s.held = 0;
    s.mana -= cost;
    if (held != T_Endurance && held != T_Faerie_Macabre) s.flags |= OPPCAST;
    return s;
}
INLINE bool maySpell(const State& s) { return ctx->maxSpells < 0 || s.spells < ctx->maxSpells; }
// Your counterspells against their spell: f(state) for each way
template <class F> static void answers(const State& s, F f) {
    if (!maySpell(s)) return;
    static const u8 cards[2] = {C_Force_of_Will, C_Daze};
    for (int card : cards) {
        if (!s.hand.has(card) || (card == C_Daze && s.mana >= 1)) continue;
        costs(s, card, [&](State p, bool, int) {
            toGy(p, card);
            p.storm++; p.spells++;
            f(p);
            return false;
        });
    }
}
// They cast this: you counter it (then stopped(state) goes on), or it happens (node)
template <class F> static Node orCounter(const State& s, F stopped, Node node) {
    Kids k;
    answers(s, [&](const State& p) { k.add(stopped(p)); });
    if (!k.n) return node;
    k.add(silent(node));
    return k.done(OR);
}
static Node countered(const State& st, int card) { State s = st; toGy(s, card); return you(s); }

static Node oppCounter(const State& st, int held, int card, int black, int target, bool real) {
    State s = oppSpent(st, held, real);
    Kids k;
    int tax = held == T_Daze ? 1 : held == T_Spell_Pierce ? 2 : held == T_Flusterstorm ? st.storm + 1 : 0;
    if (tax && tax <= 15) {
        static const u8 any[15] = {255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255};
        pay(s, any, tax, false, [&](const State& p, bool, int) { k.add(resolve(p, card, black, target)); return false; });
    }
    answers(s, [&](const State& p) { k.add(resolve(p, card, black, target)); });
    if (s.hand.has(C_Veil_of_Summer) && maySpell(s)) {
        State v0 = s;
        v0.hand.remove(C_Veil_of_Summer);
        static const u8 green[1] = {16};
        pay(v0, green, 1, false, [&](State v, bool, int) {
            toGy(v, C_Veil_of_Summer);
            v.flags |= VEIL; v.storm++; v.spells++;
            bool ok = !IS(v, OPPCAST) || draw(v, 1);
            k.add(ok ? resolve(v, card, black, target) : LOSE);
            return false;
        });
    }
    k.add(countered(s, card));
    return k.done(OR);
}
// They cast Brain Freeze on you: see Checker.frozen
template <class F> static Node frozen(const State& st, int copies, bool real, F then) {
    State s = oppSpent(st, T_Brain_Freeze, real);
    Kids k;
    answers(s, [&](State p) { mill(p, 3 * copies); k.add(then(p)); });
    mill(s, 3 * copies + 3);
    k.add(silent(then(s)));
    return k.done(OR);
}
INLINE bool freezes(const State& s, int card) { return card != C_Thassas_Oracle && !IS(s, VEIL) && s.mana >= 2 && s.ln; }
static Node gyCard(const State& st, int held, int target, int card, int black, bool real) {
    State s = oppSpent(st, held, real);
    if (held == T_Faerie_Macabre) {  // up to two cards: a second copy is what you'd fall back on
        s.gy.remove(target);
        if (s.gy.has(target)) s.gy.remove(target);
        toGy(s, card);
        return you(s);
    }
    Kids k;
    answers(s, [&](const State& p) { k.add(resolve(p, card, black, target)); });
    State f = s;
    f.gy.drop(target);
    f.hand.drop(target);
    int n = 0;
    for (int i = 0; i < s.ln; i++) if (s.lib[i] != target) f.lib[n++] = s.lib[i];
    for (int i = n; i < LIB; i++) f.lib[i] = 0;
    f.ln = n;
    toGy(f, card);
    k.add(silent(you(f)));
    return k.done(OR);
}

// --- cards they might have ----------------------------------------------------------------------------------
struct Asker {  // Checker.perhaps: put together what they could use here
    Maybe* m; int n = 0; int turns;
    Asker(const State& st, Build b, int most) : m(nullptr) {
        turns = min(max(0, turnsGiven(st)), TURNS - 1);
        used = (used + 7) & ~7u;
        m = (Maybe*)alloc<u8>(sizeof(Maybe) + sizeof(Ask) * most);
        m->st = st; m->build = b; m->card = m->unc = m->black = m->target = 0;
    }
    void ask(int threat, bool more = false) {
        const State& s = m->st;
        double p = ctx->chance[threat][turns][min((int)s.mana, MANA - 1)];
        if (p <= 0) return;
        Ask a = {p, 0, 0, (u8)threat, more};
        if (more) {
            const double* g = ctx->again[threat][min(turns + 1, TURNS - 1)][min(max((int)s.mana, ctx->oppLands), MANA - 1)];
            a.hard = g[0]; a.daze = g[1];
        }
        int i = n++;
        for (; i > 0 && m->asks[i - 1].p < p; i--) m->asks[i] = m->asks[i - 1];  // likeliest first, else in the order asked
        m->asks[i] = a;
    }
    Node done();
};
static Node built(const Maybe* m, u32 live);
Node Asker::done() {
    m->n = n;
    if (!n) return built(m, m->st.live);
    Node r = {MAYBE, 0, 0, {nullptr}};
    r.mb = m;
    return r;
}

static Node castBuild(const State& s, int card, bool unc, int black, int target) {
    bool safe = unc || IS(s, VEIL);
    Kids k;
    if (s.held && !safe && canCounter(s, s.held - 1, card)) k.add(oppCounter(s, s.held - 1, card, black, target, true));
    if (s.held - 1 == T_Brain_Freeze && freezes(s, card)) k.add(frozen(s, s.storm, true, [&](const State& p) { return resolve(p, card, black, target); }));
    if (s.held - 1 == T_Orcish_Bowmasters && draws(card) && s.mana >= price(s)) {
        State b = bowmasters(s);
        k.add(b.life > 0 ? resolve(b, card, black, target) : LOSE);
    }
    if (target != NONE) {  // gy_hate
        int h = s.held - 1;
        if (h == T_Faerie_Macabre || h == T_Surgical_Extraction) k.add(gyCard(s, h, target, card, black, true));
        if (IS(s, CRYPT)) {
            State g = s;
            g.gy = {{0, 0}}; g.flags &= ~CRYPT;
            toGy(g, card);
            k.add(you(g));
        }
        if (drs(s) && s.mana >= 1) {
            State g = s;
            g.flags -= DRS; g.mana--; g.gy.remove(target);
            toGy(g, card);
            k.add(you(g));
        }
        if (IS(s, ONCE)) {
            State g = s;
            g.flags &= ~ONCE; g.gy.remove(target);
            toGy(g, card);
            k.add(you(g));
        }
    }
    if (!k.n) return resolve(s, card, black, target);
    k.add(silent(resolve(s, card, black, target)));
    return k.done(AND);
}
static Node castWindowOne(const State& st, int card, bool unc, int black, int target) {
    bool safe = unc || IS(st, VEIL);
    int mv = CMV[card];
    if (!safe && ((ctx->chalice >> mv & 1) || (mv == 1 && controls(st, O_Chalice_of_the_Void_on_1)) || (mv == 2 && controls(st, O_Chalice_of_the_Void_on_2)))) {
        Kids k(1);
        k.add(countered(st, card));
        return k.done(AND);
    }
    if (!st.live) return castBuild(st, card, unc, black, target);
    Asker a(st, B_CAST, 11);
    a.m->card = card; a.m->unc = unc; a.m->black = black; a.m->target = target;
    for (u32 x = st.live; x; x &= x - 1) {
        int t = __builtin_ctz(x);
        if ((COUNTER_MASK >> t & 1) && !safe && canCounter(st, t, card)) a.ask(t, !st.held);
        else if (target != NONE && (t == T_Faerie_Macabre || t == T_Surgical_Extraction)) a.ask(t);
        else if (t == T_Brain_Freeze && freezes(st, card)) a.ask(t);
    }
    return a.done();
}
static Node castWindow(const State& st, int card, bool unc, int black) {
    if (card != C_Unearth) return castWindowOne(st, card, unc, black, NONE);
    Kids k;
    st.gy.each([&](int c) {
        if (CKIND[c] == K_creature && CMV[c] <= 3) k.add(castWindowOne(st, card, unc, black, c));
        return false;
    });
    return k.done(OR);
}

// --- what each spell does -----------------------------------------------------------------------------------
INLINE void enters(State& s, int card) {
    if (card == C_Deathrite_Shaman) s.shaman += 1 << SS;
    else s.devotion += CDEV[card];
}
static Node resolve(const State& st0, int card, int black, int target) {
    State st = st0;
    if (CKIND[card] == K_instant || CKIND[card] == K_sorcery) toGy(st, card);
    auto drawn = [](State s, int n) { return draw(s, n) ? you(s) : LOSE; };
    switch (card) {
    case C_Thassas_Oracle:
    case C_Narcomoeba:
        st.devotion += CDEV[card];
        return card == C_Thassas_Oracle ? oracleTrigger(st) : you(st);
    case C_Deathrite_Shaman:
        enters(st, card);
        return you(st);
    case C_Dark_Ritual:
        st.pool += 3 << PB;
        return you(st);
    case C_Manamorphose: {
        if (!draw(st, 1)) return LOSE;
        static const u16 made[5] = {2 << PU, 2 << PB, (1 << PU) + (1 << PB), (1 << PU) + (1 << PG), (1 << PB) + (1 << PG)};
        Kids k(5);
        for (u16 m : made) { State s = st; s.pool += m; k.add(you(s)); }
        return k.done(OR);
    }
    case C_Brainstorm: {
        if (!draw(st, 3)) return LOSE;
        Kids k(32);
        st.hand.each([&](int top) {
            State a = st;
            a.hand.remove(top);
            a.hand.each([&](int second) {
                State s = a;
                s.hand.remove(second);
                putOnTop(s, second); putOnTop(s, top);
                k.add(you(s));
                return false;
            });
            return false;
        });
        return k.done(OR);
    }
    case C_Ponder: {
        int n = min(3, (int)st.ln);
        if (!n) return LOSE;  // you'd draw from an empty library
        u8 a[3];
        for (int i = 0; i < n; i++) a[i] = st.lib[i];
        for (int i = 1; i < n; i++) for (int j = i; j > 0 && a[j - 1] > a[j]; j--) { u8 t = a[j]; a[j] = a[j - 1]; a[j - 1] = t; }
        Kids k(6);
        do {
            State s = st;
            for (int i = 0; i < n; i++) s.lib[i] = a[i];
            k.add(drawn(s, 1));
        } while (nextOrder(a, n));
        return k.done(OR);
    }
    case C_Consider: {
        if (!st.ln) return LOSE;
        Kids k(2);
        State m = st;
        mill(m, 1);
        k.add(draw(m, 1) ? arrives(st, m) : LOSE); k.add(drawn(st, 1));
        return k.done(OR);
    }
    case C_Thought_Scour: {
        Kids k(2);
        State m = st;
        mill(m, 2);
        k.add(draw(m, 1) ? arrives(st, m) : LOSE);
        Node them = shun ? LOSE : drawn(st, 1);
        them.tag |= T_THEM;
        k.add(them);
        return k.done(OR);
    }
    case C_Treasure_Cruise:
        return drawn(st, 3);
    case C_Demonic_Tutor:
    case C_Mystical_Tutor: {
        Bag lib = {{0, 0}};
        for (int i = 0; i < st.ln; i++) lib.add(st.lib[i]);
        Kids k;
        bool any = card == C_Demonic_Tutor;
        lib.each([&](int c) {
            if (!any && CKIND[c] != K_instant && CKIND[c] != K_sorcery) return false;
            State s = st;
            removeLib(s, c);
            if (any) s.hand.add(c);
            k.add(shuffled(s, false, any ? (int)NONE : c));
            return false;
        });
        if (any && !k.n) return you(st);
        if (!any) k.add(shuffled(st, false));
        return k.done(OR);
    }
    case C_Unearth:
        if (!st.gy.has(target)) return you(st);
        st.gy.remove(target);
        if (controls(st, O_Containment_Priest)) return you(st);
        enters(st, target);
        return target == C_Thassas_Oracle ? oracleTrigger(st) : you(st);
    case C_Cauldrons_Gift: {
        if (black >= 3) mill(st, 4);
        Kids k;
        if (!controls(st, O_Containment_Priest))
            st.gy.each([&](int c) {
                if (CKIND[c] != K_creature) return false;
                State s = st;
                s.gy.remove(c);
                enters(s, c);
                k.add(c == C_Thassas_Oracle ? oracleTrigger(s) : you(s));
                return false;
            });
        k.add(you(st));
        return k.done(OR);
    }
    case C_Thoughtseize: {
        st.life -= 2;
        if (st.life <= 0) return LOSE;
        if (!st.held) return you(st);
        st.held = 0;
        Kids k(1);
        k.add(you(st));
        return k.done(OR);
    }
    case C_Fatal_Push: {
        int limit = IS(st, REVOLT) ? 4 : 2;
        Kids k;
        for (int o = 0; o < NO; o++)
            if (controls(st, o) && OCOST[o] <= limit) {
                State s = st;
                s.theirs -= 1u << 2 * o;
                if (drs(s) > (int)(s.theirs >> 2 * O_Deathrite_Shaman & 3)) s.flags -= DRS;
                k.add(you(s));
            }
        return k.n ? k.done(OR) : you(st);
    }
    case C_Veil_of_Summer:
        st.flags |= VEIL;
        return IS(st, OPPCAST) ? drawn(st, 1) : you(st);
    case C_Chrome_Mox: {
        Kids k(8);
        State s = st;
        s.mox += 1ull << 3;  // imprinting nothing: it comes in tapped, as far as mana goes
        k.add(you(s));
        st.hand.each([&](int c) {
            if (CLAND[c] >= 0 || CKIND[c] == K_artifact || CMOX[c] < 0) return false;
            State m = st;
            m.hand.remove(c);
            m.mox += 1ull << 6 * CMOX[c];
            k.add(you(m));
            return false;
        });
        return k.done(OR);
    }
    }
    return you(st);
}

static Node winNow(const State& s) {
    if (s.ln > s.devotion || s.life <= 0) return you(s);
    State w = s;
    w.flags |= WON;
    Kids k(1);
    k.add(you(w));
    return k.done(OR);
}
static Node endurance(const State& s, bool real) {
    State e = oppSpent(s, T_Endurance, real);
    State bottom = e;
    e.gy.each([&](int c) { for (int i = e.gy.count(c); i-- && bottom.ln < LIB;) bottom.lib[bottom.ln++] = c; return false; });
    bottom.gy = {{0, 0}};
    Kids k;
    answers(e, [&](const State& p) { k.add(winNow(p)); });
    k.add(silent(winNow(bottom)));
    return k.done(OR);
}
static Node shown(const State& s) {
    if (s.held - 1 == T_Endurance && !s.gy.empty() && (s.mana >= 3 || canExile(s))) {  // evoked for free if they can
        Kids k(2);
        k.add(endurance(s, true)); k.add(silent(winNow(s)));
        return k.done(AND);
    }
    int t = s.held - 1;
    bool shoot = (t == T_Kill || t == T_Exile || t == T_Bounce) && s.devotion >= 2;
    if ((shoot || (t == T_Orcish_Bowmasters && s.devotion % 2)) && s.mana >= price(s)) {
        State spent = s, after;
        spent.held = 0; spent.mana -= price(s);
        after = spent;
        after.devotion -= shoot ? 2 : 1;
        if (t == T_Kill) toGy(after, C_Thassas_Oracle);
        else if (t == T_Bounce) after.hand.add(C_Thassas_Oracle);
        Kids k(2);
        k.add(orCounter(spent, winNow, winNow(after))); k.add(silent(winNow(s)));
        return k.done(AND);
    }
    return winNow(s);
}
static Node inResponse(const State& s) {
    if (!s.live) return shown(s);
    Asker a(s, B_RESPONSE, 6);
    if (s.devotion >= 2) {
        static const u8 kills[3] = {T_Kill, T_Exile, T_Bounce};
        for (int t : kills) if (s.live >> t & 1) a.ask(t);
    }
    if ((s.live >> T_Orcish_Bowmasters & 1) && s.devotion % 2 && s.mana >= 2) a.ask(T_Orcish_Bowmasters);
    if ((s.live >> T_Endurance & 1) && !s.gy.empty() && (s.mana >= 3 || canExile(s))) a.ask(T_Endurance);
    return a.done();
}
static Node stifled(const State& s0, int held, bool real) {
    State s = oppSpent(s0, held, real);
    Kids k;
    answers(s, [&](const State& p) { k.add(inResponse(p)); });
    k.add(silent(you(s)));
    return k.done(OR);
}
static Node oracleBuild(const State& s) {
    int h = s.held - 1;
    if ((h == T_Stifle || h == T_Consign_to_Memory) && s.mana >= 1) {
        Kids k(2);
        k.add(stifled(s, h, true)); k.add(silent(inResponse(s)));
        return k.done(AND);
    }
    return inResponse(s);
}
static Node oracleTrigger(const State& st) {
    if (!st.live) return oracleBuild(st);
    Asker a(st, B_ORACLE, 2);
    static const u8 both[2] = {T_Consign_to_Memory, T_Stifle};
    for (int t : both) if ((st.live >> t & 1) && st.mana >= 1) a.ask(t);
    return a.done();
}

// --- turns --------------------------------------------------------------------------------------------------
static Node advance(const State& st) {
    State s = st;
    if (IS(st, ENDSTEP)) {
        s.lands = untapAll(s.lands); s.mox = untapAll(s.mox);
        s.shaman = sham(s, SR) + sham(s, SS) + sham(s, ST);
        s.storm = 0; s.turn++;
        s.flags &= ~(VEIL | OPPCAST | REVOLT);
    }
    s.pool = 0;
    s.flags = (s.flags & ~(UPKEEP | ENDSTEP)) | MAIN | LANDDROP;
    return draw(s, 1, true) ? you(s) : LOSE;
}
static Node stripGo(const State& s) {
    Node node = advance(s);
    if (!IS(s, STRIP) || !s.lands) return node;
    Kids k;
    for (int l = 0; l < NL; l++) {
        bool up = untapped(s.lands, l);
        if (!up && !tapped(s.lands, l)) continue;
        State g = s;
        g.lands -= 1ull << (6 * l + (up ? 0 : 3));
        g.flags &= ~STRIP; g.ogy++;
        toGy(g, LCARD[l]);
        k.add(advance(g));
    }
    k.add(silent(node));
    return k.done(AND);
}
static State withoutShaman(const State& s) {  // the first of them in the order r, s, t
    State d = s;
    d.live = 0;
    d.shaman -= sham(s, SR) ? 1 << SR : sham(s, SS) ? 1 << SS : 1 << ST;
    return d;
}
INLINE bool freezesUpkeep(const State& s) { return s.mana >= 2 && s.ln; }
INLINE int upkeepCopies(const State& s) { return IS(s, UPKEEP) ? s.storm : 0; }
static Node advanceBuild(const State& s) {
    int h = s.held - 1;
    if ((h == T_Kill || h == T_Exile || h == T_Bounce) && s.shaman && s.mana >= price(s)) {
        State shot = withoutShaman(s);
        shot.live = s.live; shot.held = 0; shot.mana -= price(s);
        Kids k(2);
        k.add(stripGo(shot)); k.add(silent(stripGo(s)));
        return k.done(AND);
    }
    if (s.held - 1 != T_Brain_Freeze || !freezesUpkeep(s)) return stripGo(s);
    Kids k(2);
    k.add(frozen(s, upkeepCopies(s), true, stripGo));
    k.add(silent(stripGo(s)));
    return k.done(AND);
}
static Node stripThenAdvance(const State& st) {
    static const u8 kills[3] = {T_Kill, T_Exile, T_Bounce};
    bool shoot = st.shaman && (st.live & (1u << T_Kill | 1u << T_Exile | 1u << T_Bounce)), freeze = (st.live >> T_Brain_Freeze & 1) && freezesUpkeep(st);
    if (!shoot && !freeze) return advanceBuild(st);
    Asker a(st, B_ADVANCE, 4);
    if (shoot) for (int t : kills) if (st.live >> t & 1) a.ask(t);
    if (freeze) a.ask(T_Brain_Freeze);
    return a.done();
}
static Node attacks(const State& s) {
    if (!IS(s, RAGAVAN) || s.devotion > 0) return you(s);
    State hit = s;
    hit.life -= 2; hit.taken += 2;
    if (hit.ln) dropTop(hit, 1);
    Node node = hit.life > 0 ? you(hit) : LOSE;
    Kids k(2);
    if (sham(s, SR) || sham(s, SS)) {
        State b = s;
        b.shaman -= sham(s, SS) ? 1 << SS : 1 << SR;
        b.flags &= ~RAGAVAN;
        Kids c(2);
        c.add(you(b)); c.add(node);
        k.add(c.done(OR));
    } else k.add(node);
    k.add(silent(you(s)));
    return k.done(AND);
}
INLINE int playCost(int t) {
    return t == T_Discard ? ctx->cost[t] : t == T_Sheoldred_the_Apocalypse ? 4 : t == T_Blood_Moon || t == T_Harbinger_of_the_Seas || t == T_Anointed_Peacekeeper ? 3
         : t == T_Reanimate ? 1 : t == T_Strip_Mine || t == T_Graveyard_artifact ? 0 : 2;
}
static bool hasSpell(const State& s) { return s.hand.each([](int c) { return CLAND[c] < 0; }); }
static bool hasCreature(const State& s) { return s.gy.each([](int c) { return CKIND[c] == K_creature; }); }
static Node theirPlay(const State& s0, int t, int cost);
static Node knownPlay(const State& s) {  // the card you know about, if it's one they'd play now
    int t = s.held - 1, cost = price(s), lands = ctx->oppLands + turnsGiven(s);
    if (t < 0 || cost > lands || ((HELD_MASK >> t & 1) && t != T_Orcish_Bowmasters)) return attacks(s);
    if ((t == T_Discard && !hasSpell(s)) || (t == T_Reanimate && !hasCreature(s))) return attacks(s);
    State b = s;
    Kids k(2);
    if (t == T_Orcish_Bowmasters) {
        b.mana = lands;
        b = bowmasters(b);
        k.add(b.life > 0 ? attacks(b) : LOSE);
    } else {
        b.held = 0;
        k.add(theirPlay(b, t, cost));
    }
    k.add(silent(attacks(s)));
    return k.done(AND);
}
static Node theirTurn(const State& st) {
    if (!st.live) return knownPlay(st);
    Asker a(st, B_TURN, NT);
    for (u32 x = st.live; x; x &= x - 1) {
        int t = __builtin_ctz(x);
        if (HELD_MASK >> t & 1) continue;
        if (t == T_Discard) {  // only if there's something for them to take
            if (hasSpell(st)) a.ask(t);
        } else if (t == T_Reanimate) {
            if (hasCreature(st)) a.ask(t);
        } else a.ask(t);
    }
    return a.done();
}
static Node theirPlay(const State& bare, int t, int cost) {  // what happens when they do play it
    int lands = ctx->oppLands + turnsGiven(bare);
    auto unless = [&](int cost, Node node) {
        State s = bare;
        s.mana = max(0, lands - cost);
        return orCounter(s, attacks, node);
    };
    auto plays = [&](int o, int cost) {
        State s = bare;
        addTheirs(s, o);
        s.mana = max(0, lands - cost);
        return attacks(s);
    };
    State s = bare;
    switch (t) {
    case T_Strip_Mine: s.flags |= STRIP; return attacks(s);
    case T_Ragavan: s.flags |= RAGAVAN; return unless(cost, attacks(s));
    case T_Graveyard_artifact: s.flags |= CRYPT; return unless(cost, attacks(s));
    case T_Discard: {
        Kids k(8);
        bare.hand.each([&](int c) {
            if (CLAND[c] >= 0) return false;
            State g = bare;
            g.hand.remove(c);
            toGy(g, c);
            k.add(attacks(g));
            return false;
        });
        return unless(cost, k.done(AND));
    }
    case T_Reanimate: {  // the Oracle you were going to Unearth
        Kids k(8);
        bare.gy.each([&](int c) {
            if (CKIND[c] != K_creature) return false;
            State g = bare;
            g.gy.remove(c);
            k.add(attacks(g));
            return false;
        });
        return unless(cost, k.done(AND));
    }
    case T_Chalice_of_the_Void: {
        Kids k(2);
        for (int n = 1; n <= 2; n++)
            if (2 * n <= lands + 1) k.add(silent(unless(2 * n, plays(n == 1 ? O_Chalice_of_the_Void_on_1 : O_Chalice_of_the_Void_on_2, 2 * n))));
        return k.done(AND);
    }
    }
    return unless(cost, plays(TPLAYS[t], cost));
}

// What happens if they do use the card, and the position if they don't
static Node usedNode(const Maybe* m, int t) {
    State bare = m->st;
    bare.live = 0;
    switch (m->build) {
    case B_TURN: return theirPlay(bare, t, playCost(t));
    case B_ADVANCE: return t == T_Brain_Freeze ? frozen(bare, upkeepCopies(bare), false, stripGo) : stripGo(withoutShaman(m->st));
    case B_ORACLE: return stifled(bare, t, false);
    case B_CAST:
        if (COUNTER_MASK >> t & 1) return oppCounter(bare, t, m->card, m->black, m->target, false);
        if (t == T_Brain_Freeze) return frozen(bare, bare.storm, false, [&](const State& p) { return resolve(p, m->card, m->black, m->target); });
        return gyCard(bare, t, m->target, m->card, m->black, false);
    case B_RESPONSE: {
        if (t == T_Endurance) return endurance(bare, false);
        State spent = bare;
        if (t == T_Orcish_Bowmasters) {
            spent.mana -= 2;
            State g = spent;
            g.devotion--;
            return orCounter(spent, shown, shown(g));
        }
        spent.mana = max(0, bare.mana - ctx->cost[t]);
        State g = bare;
        g.devotion -= 2;
        if (t == T_Kill) toGy(g, C_Thassas_Oracle);
        else if (t == T_Bounce) g.hand.add(C_Thassas_Oracle);
        return orCounter(spent, shown, shown(g));
    }
    }
    return LOSE;
}
static Node built(const Maybe* m, u32 live) {
    State s = m->st;
    s.live = live;
    switch (m->build) {
    case B_TURN: return knownPlay(s);
    case B_ADVANCE: return advanceBuild(s);
    case B_CAST: return castBuild(s, m->card, m->unc, m->black, m->target);
    case B_ORACLE: return oracleBuild(s);
    case B_RESPONSE: return shown(s);
    }
    return LOSE;
}

// --- your moves ---------------------------------------------------------------------------------------------
// A land enters: f(node) for each way
template <class F> static bool enterLand(const State& st, int l, int tag, F f) {
    auto with = [&](const State& s, bool tap) { State r = s; r.lands += 1ull << (6 * l + (tap ? 3 : 0)); return r; };
    auto go = [&](Node n, int extra = 0) { n.tag |= tag | extra; return f(n); };
    if (moon(st) && LKIND[l] != L_basic) return go(you(with(st, false)));
    switch (LKIND[l]) {
    case L_shock:
        if (st.life > 2) {
            State p = st;
            p.life -= 2;
            if (go(you(with(p, false)), T_PAY2)) return true;
        }
        return go(you(with(st, true)));
    case L_fast: return go(you(with(st, allCount(st.lands) > 2)));
    case L_tapped: {
        State s = with(st, true);
        if (!s.ln) return go(you(s));
        Node n = surveil(s);
        return go(n.kids[0]) || go(n.kids[1]);
    }
    }
    return go(you(with(st, false)));
}
static Node crack(const State& st0, int l) {
    State st = st0;
    st.lands -= 1ull << 6 * l;
    st.life--;
    st.flags |= REVOLT;
    if (st.life <= 0) return LOSE;
    toGy(st, LCARD[l]);
    Bag lib = {{0, 0}};
    for (int i = 0; i < st.ln; i++) lib.add(st.lib[i]);
    Kids k(8);
    lib.each([&](int c) {
        int t = CLAND[c];
        if (t < 0 || !(landTypes(st, t) & LFINDS[l])) return false;
        State base = st;
        removeLib(base, c);
        if (LKIND[t] == L_tapped && !moon(st)) {
            base.lands += 1ull << (6 * t + 3);
            k.add(shuffled(base, true));
            return false;
        }
        enterLand(base, t, 0, [&](Node n) {
            Node s = shuffled(*n.st, false);
            s.tag |= n.tag;
            k.add(s);
            return false;
        });
        return false;
    });
    k.add(shuffled(st, false));
    return k.done(OR);
}
// Every move from here, in the order Checker.moves() lists them: f(node), true stops it
template <class F> static bool moves(const State& st, F f) {
    bool main = IS(st, MAIN);
    if (main && IS(st, LANDDROP))
        for (int l = 0; l < NL; l++) {
            if (!st.hand.has(LCARD[l])) continue;
            State b = st;
            b.hand.remove(LCARD[l]);
            b.flags &= ~LANDDROP;
            if (enterLand(b, l, T_PLAY, f)) return true;
        }
    if (!moon(st))
        for (int l = 0; l < NL; l++)
            if (LKIND[l] == L_fetch && untapped(st.lands, l)) {
                Node n = crack(st, l);
                n.tag |= T_CRACK;
                if (f(n)) return true;
            }
    if (maySpell(st) && st.hand.each([&](int card) {
            if (CLAND[card] >= 0 || CNOCAST[card]) return false;
            if (CKIND[card] != K_instant && !main) return false;
            if (card == C_Deathrite_Shaman && st.turn >= ctx->maxTurn) return false;
            return costs(st, card, [&](State p, bool unc, int black) {
                int tag = 0;
                if (card == C_Thassas_Oracle) {
                    int cav = CLAND[C_Cavern_of_Souls];
                    tag = T_ORACLE | (tapped(p.lands, cav) > tapped(st.lands, cav) ? T_CAVERN : 0);
                }
                p.storm++; p.spells++;
                Node n = castWindow(p, card, unc, black);
                n.tag |= tag;
                return f(n);
            });
        })) return true;
    if (st.hand.has(C_Unearth)) {
        static const u8 two[2] = {255, 255};
        if (pay(st, two, 2, false, [&](State s, bool, int) {
                s.hand.remove(C_Unearth);
                toGy(s, C_Unearth);
                return f(draw(s, 1) ? you(s) : LOSE);
            })) return true;
    }
    if (!main && (!IS(st, ENDSTEP) || st.turn + 1 <= ctx->maxTurn))
        if (f(stripThenAdvance(st))) return true;
    if (main && st.turn + 1 <= ctx->maxTurn) {
        State p = st;
        int ready = min(3, (int)(st.theirs >> 2 * O_Deathrite_Shaman & 3) + (ctx->shamanComing && st.turn > ctx->firstTurn));
        p.flags = (p.flags & (DRS - 1) & ~(MAIN | LANDDROP | VEIL | OPPCAST | STRIPHAND)) | ENDSTEP | ready * DRS | (IS(st, STRIPHAND) ? STRIP : 0);  // their Shamans untap
        p.pool = 0; p.storm = 0; p.mana = max(1, ctx->oppLands);
        if (f(theirTurn(p))) return true;
    }
    return false;
}

// --- what it has already worked out -------------------------------------------------------------------------
struct Key { u64 a, b; };
struct Entry { u64 a, b, v; };
// Most piles need little of this, and a small table stays in the processor's cache, which is much faster. A pile that
// fills it is done again with the big one: see rate()
enum : u32 { SMALL = 1u << 16, BIG = 1u << 19 };
static Entry table[BIG];
static u32 slots = BIG, filled;
static bool overflowed;
static Entry spill;
enum Salt : u64 { S_TURNS = 1, S_SCORE = 2, S_FOLLOW = 3, S_BRIEF = 4 };

INLINE Key hash(const State& s, u64 salt) {
    const u64* w = (const u64*)&s;
    salt |= (u64)(u8)low << 48 | (u64)shun << 56;
    u64 a = salt * 0x9E3779B97F4A7C15ull + (u64)(ctx - boards), b = a ^ 0xD1B54A32D192ED03ull;
    for (u32 i = 0; i < sizeof(State) / 8; i++) {
        a = (a ^ w[i]) * 0xFF51AFD7ED558CCDull; a ^= a >> 32;
        b = (b + w[i]) * 0xC4CEB9FE1A85EC53ull; b ^= b >> 29;
    }
    return {a, b | 1};
}
// The place for this position's answer. If it's new, `fresh` is what it starts as
static Entry* slot(Key k, u64 fresh, bool* isNew = nullptr) {
    u32 i = (u32)(k.a >> 7) & (slots - 1);
    while (table[i].b) {
        if (table[i].a == k.a && table[i].b == k.b) { if (isNew) *isNew = false; return &table[i]; }
        i = (i + 1) & (slots - 1);
    }
    if (isNew) *isNew = true;
    if (filled > slots / 8 * 7) { tooBig = overflowed = true; spill.v = fresh; return &spill; }
    filled++;
    table[i] = {k.a, k.b, fresh};
    return &table[i];
}
static void forget() {
    for (u32 i = 0; i < slots; i++) table[i].b = 0;
    filled = 0;
}
static void useTable(u32 size) {
    if (size == slots) return;
    forget();
    slots = size;
    forget();
}
INLINE u64 bits(double d) { return __builtin_bit_cast(u64, d); }
INLINE double real(u64 v) { return __builtin_bit_cast(double, v); }

static bool anyVeil, anyPush, anyShaman;  // does this pile, or your hand, have one at all?
static State norm(const State& st) {  // drop details that can't matter on this board
    State s = st;
    if (s.live && s.turn >= ctx->maxTurn) s.live &= HELD_MASK;
    if (s.held - 1 != T_Flusterstorm && !(st.live >> T_Flusterstorm & 1)) s.storm = s.held - 1 == T_Brain_Freeze || (st.live >> T_Brain_Freeze & 1) ? min((int)s.storm, 2) : 0;
    if (ctx->maxSpells < 0) s.spells = 0;
    bool veil = anyVeil, push = anyPush, shaman = anyShaman;
    if (veil || push || shaman) {
        veil = s.hand.has(C_Veil_of_Summer); push = s.hand.has(C_Fatal_Push); shaman = s.hand.has(C_Deathrite_Shaman) || s.gy.has(C_Deathrite_Shaman) || s.shaman;
        for (int i = 0; i < s.ln; i++) { veil |= s.lib[i] == C_Veil_of_Summer; push |= s.lib[i] == C_Fatal_Push; shaman |= s.lib[i] == C_Deathrite_Shaman; }
    }
    if (!veil) s.flags &= ~OPPCAST;
    if (!push) s.flags &= ~REVOLT;
    if (!shaman) s.ogy = 0;
    if (low == ANY_LIFE) s.taken = 0;
    return s;
}

// --- the search ---------------------------------------------------------------------------------------------
static int nodes, limit = 300000;
static double goal;     // the chance that goes with the pile's fastest win: the line has to win that fast
static int goalTurn;
static u32 keep;        // the unseen cards bestLine() has in mind
static double assume;

// Most positions the search meets can't win in time. This spots many of them without playing them out, by giving you the
// benefit of every doubt: it ignores taxes, life and most colors, lets you use every card you could possibly see, and only
// says no when even that can't get to Thassa's Oracle or make the library small enough. The opponent can always choose to do
// nothing, so what their cards could do for you doesn't come into it.
struct Mask { u64 w[2]; };
template <class P> static constexpr Mask cardsWhere(P p) {
    Mask m = {{0, 0}};
    for (int c = 0; c < NC; c++) if (p(c)) m.w[c / PER] |= 7ull << (c % PER * 3);
    return m;
}
template <class P> static constexpr u64 landsWhere(P p) { u64 r = 0; for (int l = 0; l < NL; l++) if (p(l)) r |= 7ull << 6 * l; return r; }
static constexpr bool makesBlue(int l) { return LKIND[l] == L_fetch || LCOLORS[l][0] == 2 || LCOLORS[l][1] == 2; }
static constexpr Mask ALL_LANDS = cardsWhere([](int c) { return CLAND[c] >= 0; });
static constexpr Mask FETCHES = cardsWhere([](int c) { return CLAND[c] >= 0 && LKIND[CLAND[c]] == L_fetch; });
static constexpr Mask FETCHABLE = cardsWhere([](int c) { return CLAND[c] >= 0 && LTYPES[CLAND[c]]; });
static constexpr u64 BLUE_LANDS = landsWhere(makesBlue), NONBASIC = landsWhere([](int l) { return LKIND[l] != L_basic; }),
                     FETCH_LANDS = landsWhere([](int l) { return LKIND[l] == L_fetch; }), CAVERN = landsWhere([](int l) { return LKIND[l] == L_cavern; });
INLINE int among(const Bag& b, const Mask& m) { Bag x = {{b.w[0] & m.w[0], b.w[1] & m.w[1]}}; return x.size(); }

static bool hopeless(const State& s, int by) {
    int later = by - s.turn;  // turns of yours still to come
    bool main = IS(s, MAIN), endStep = IS(s, ENDSTEP);
    if (later < endStep) return true;
    if (later > 1) return false;
    int O = C_Thassas_Oracle;
    Bag lib = {{0, 0}};
    for (int i = 0; i < s.ln; i++) lib.add(s.lib[i]);
    Bag cards = {{s.hand.w[0] + lib.w[0], s.hand.w[1] + lib.w[1]}};
    if (cards.has(C_Veil_of_Summer) || cards.has(C_Cauldrons_Gift)) return false;
    // mana from what's in play: now, and next turn. Cavern of Souls only makes blue for Oracle
    int m = moon(s);
    u64 up = s.lands & UNTAPPED, all64 = up + (s.lands >> 3 & UNTAPPED);
    u64 blueLand = !m ? BLUE_LANDS : m == 2 ? BLUE_LANDS | NONBASIC : BLUE_LANDS & ~NONBASIC;
    int moxBlue = 6 * CMOX[C_Brainstorm], moxUp = s.mox >> moxBlue & 7, moxAll = moxUp + (s.mox >> (moxBlue + 3) & 7);
    int sh = sham(s, SR), shAll = sh + sham(s, SS) + sham(s, ST);
    int blueNow = (s.pool >> PU & 15) + total3(up & blueLand, LOW6) + moxUp + sh;
    int allNow = poolSize(s.pool) + total3(up, LOW6) + untappedCount(s.mox) + sh;
    int blueNext = later ? total3(all64 & blueLand, LOW6) + moxAll + shAll : 0;
    int allNext = later ? total3(all64, LOW6) + allCount(s.mox) + shAll : 0;
    int cavern = m ? 0 : total3((later ? all64 : up) & CAVERN, LOW6);
    int fetches = total3(all64 & FETCH_LANDS, LOW6);
    bool drop = IS(s, LANDDROP) || !main;
    int draws = later + (IS(s, UPKEEP) ? 1 : 0);
    int landsLeft = among(lib, FETCHABLE);  // a fetchland only makes the library smaller if there's something in it to find
    bool sewers = cards.has(C_Undercity_Sewers);  // its surveil can bin one more
    int oracles = cards.count(O) + s.gy.count(O), small = s.devotion + cards.count(C_Narcomoeba) + s.gy.count(C_Narcomoeba);
    Bag have = s.hand;  // the cards you could have got to
    int seen = 0;
    while (true) {
        int ld = (have.w[0] & ALL_LANDS.w[0]) || (have.w[1] & ALL_LANDS.w[1]);
        int morph = have.count(C_Manamorphose), unearths = have.count(C_Unearth);
        int extra = (ld && drop) + have.count(C_Chrome_Mox);
        int next = later ? extra + ld + have.count(C_Deathrite_Shaman) + min(unearths, s.gy.count(C_Deathrite_Shaman) + cards.count(C_Deathrite_Shaman)) : 0;
        int blue = blueNow + extra + 2 * morph + blueNext + next;
        int last = later ? blueNext + next + 2 * morph : blue;  // Oracle itself has to be paid for on the turn you win
        int all = allNow + extra + 2 * morph + 2 * have.count(C_Dark_Ritual) + allNext + next;
        int big = have.count(C_Thought_Scour) + have.count(C_Treasure_Cruise), two = have.count(C_Consider), one = have.count(C_Brainstorm) + have.count(C_Ponder);
        int tutors = have.count(C_Demonic_Tutor);  // two mana for a card: a tutor, or cycling Unearth
        int f = min(fetches + among(have, FETCHES), landsLeft);
        // how far down the library you can get with n blue spells and g of the two-mana ones
        auto dig = [&](int n, int g) {
            if (g && tutors) return (int)s.ln;
            int deep = min(n, big + one), d = draws + g + morph + 3 * deep + 2 * min(n - deep, two) + sewers;
            return min(d ? d + f : 0, (int)s.ln);
        };
        if (seen < s.ln) {  // digging can use all your mana: it might find the land that pays for Oracle
            int reach = 0; bool more = false;
            for (int g = 0; g <= tutors + unearths && 2 * g <= all; g++) reach = max(reach, dig(min(blue, all - 2 * g), g));
            if (have.has(C_Mystical_Tutor) && blue > 0)  // any instant or sorcery
                for (int i = seen; i < s.ln; i++) {
                    int c = s.lib[i];
                    if (!have.has(c) && (CKIND[c] == K_instant || CKIND[c] == K_sorcery)) { have.add(c); more = true; }
                }
            if (reach > seen || more) {
                for (; seen < reach; seen++) have.add(s.lib[seen]);
                continue;
            }
        }
        // Nothing more to find. Now Oracle's own mana has to come out of it too: cast it, or Unearth it
        int need = max(0, 2 - cavern - (ld && have.has(C_Cavern_of_Souls)));
        int most = small + 2 * (all >= 3 ? oracles : min(oracles, 1));  // the most cards the library can have left
        int depth = s.ln;
        for (int i = s.ln - 1; i >= 0; i--) if (s.lib[i] == O) depth = i;
        bool bins = s.gy.has(O) || have.has(C_Thought_Scour) || have.has(C_Consider) || sewers;
        for (int way = 0; way < 2; way++) {
            if (way ? !unearths || all < 1 || !bins : last < need || all < 2) continue;
            int k = way ? min(blue, all - 1) : blue - need, spare = all - (way ? 1 : 2);
            for (int g = 0; g <= tutors + max(0, unearths - way) && 2 * g <= spare; g++) {
                int n = min(k, spare - 2 * g), a = min(n, big), b = min(n - a, two), c = min(n - a - b, one);
                if (s.ln - draws - g - morph - f - sewers - 3 * a - 2 * b - c > most) continue;
                if (s.hand.has(O) || (way && s.gy.has(O)) || (depth < s.ln && depth < dig(n, g))) return false;
            }
        }
        return true;
    }
}

static bool wins(const Node& n, int by);
#ifdef PROVE
static i32 claims, wrong;
EXPORT i32 claimed() { return claims; }
EXPORT i32 wrongly() { return wrong; }
#endif
INLINE Entry* turnsOf(State& s) {  // what's known about a position: it surely wins by turn (low byte), and surely can't by turn (next byte, less one)
    s.live = 0;
    return slot(hash(norm(s), S_TURNS), 99);
}
static bool neverBy(const State& s, int by) {  // is it already known that this can't win by then, however much life it spends?
    int was = low; bool shunned = shun;
    low = ANY_LIFE; shun = false;
    Key k = hash(norm(s), S_TURNS);
    low = was; shun = shunned;
    for (u32 i = (u32)(k.a >> 7) & (slots - 1); table[i].b; i = (i + 1) & (slots - 1))
        if (table[i].a == k.a && table[i].b == k.b) return by <= (int)(table[i].v >> 8) - 1;
    return false;
}
static bool winsAt(const State& s, Entry* e, int by) {
    int yes = e->v & 255, no = (int)(e->v >> 8) - 1;
    if (by >= yes || by <= no) return by >= yes;
    if ((low != ANY_LIFE || shun) && neverBy(s, by)) { e->v = yes | (u64)(by + 1) << 8; return false; }
    bool noWay = hopeless(s, by);
#ifdef PROVE  // the tests build it this way to play those out too, and see that they really are
    claims += noWay;
#else
    if (noWay) { e->v = yes | (u64)(by + 1) << 8; return false; }
#endif
    if (++nodes > limit || !room()) {
        if (rushed) gaveUp = true; else tooBig = true;
        return false;
    }
    e->v = yes | (u64)(by + 1) << 8;
    u32 mark = used;
    bool before = gaveUp, won = false;
    gaveUp = false;
    moves(s, [&](const Node& n) { won = !tooBig && wins(n, by); return won || tooBig; });
    used = mark;
#ifdef PROVE
    if (won && noWay) wrong++;
#endif
    if (won) e->v = by | (u64)(no + 1) << 8;
    else if (tooBig || gaveUp) e->v = yes | (u64)(no + 1) << 8;  // not worked out, so nothing else should rely on it
    gaveUp |= before;
    return won;
}
// Can they finish you off with Deathrite Shaman right now? It exiles an instant or sorcery for 2 damage, and Doomsday is always there.
INLINE bool drained(const State& s) { return s.life <= 2 * min(drs(s), (int)s.mana); }
static bool winsState(const State& st, int by) {
    if (IS(st, WON) || !enoughLeft(st)) return enoughLeft(st) && st.turn <= by;
    if (st.turn + (IS(st, ENDSTEP) ? 1 : 0) > by || drained(st)) return false;
    State s = st;
    Entry* e = turnsOf(s);
    return winsAt(s, e, by);
}
static bool wins(const Node& n, int by) {
    switch (n.kind) {
    case END: return false;
    case YOU: return winsState(*n.st, by);
    case OR: return eachKid(n, [&](const Node& k, int) { return wins(k, by) || tooBig; }) && !tooBig;
    case AND:
    case SHUF: return !eachKid(n, [&](const Node& k, int) { return !wins(k, by); });
    case MAYBE: { u32 mark = used; bool r = wins(built(n.mb, 0), by); used = mark; return r; }
    }
    return false;
}
// The chance if they had nothing the board doesn't show: the one that goes with the first turn you can win on
static double plain(const Node& n, double floor = 0, int last = -1) {
    gaveUp = false;
    if (last < 0) last = ctx->maxTurn;
    State s; Entry* e = nullptr;
    int by = ctx->firstTurn;
    if (n.kind == YOU && !IS(*n.st, WON)) {
        if (!enoughLeft(*n.st) || drained(*n.st)) return 0;
        by = max(by, n.st->turn + (IS(*n.st, ENDSTEP) ? 1 : 0));
        if (by > last || ctx->keeps[by] <= floor) return 0;
        s = *n.st; e = turnsOf(s);
    }
    for (; by <= last; by++) {
        if (ctx->keeps[by] <= floor) break;
        if (e ? winsAt(s, e, by) : wins(n, by)) return ctx->keeps[by];
        if (tooBig) return 0;
    }
    if (gaveUp) tooBig = true;
    return 0;
}

struct Hit { double p, kept; u8 threat; };
struct Hits { Hit h[NT]; int n = 0; };
static double score(const Node& n, double floor, u32 mask);
static double follow(const Node& n);

// Your chance once they've used it, with a second counterspell counted. If it isn't above floor, any number up to floor will do
static double recover(const Maybe* m, const Ask& a, double floor) {
    double fast = plain(usedNode(m, a.threat), floor);
    if (tooBig || fast <= 0 || !a.more || (a.hard <= 0 && a.daze <= 0)) return fast;
    double best = fast * (1 - a.hard) * (1 - a.daze);
    auto second = [&](int t) { State b = m->st; b.live = 0; b.held = t + 1; return oppCounter(b, a.threat, m->card, m->black, m->target, false); };
    if (a.daze > 0) best = max(best, plain(second(T_Daze), a.hard < 1 ? best / (1 - a.hard) : 1.0) * (1 - a.hard));
    if (a.hard > 0 && !tooBig) best = max(best, plain(second(T_Force_of_Will), best));
    return best;
}
// Checker.maybe: your chance here, what cost you, and the position to go on from. Like score(), it's only exact above floor
static double maybe(const Maybe* m, u32 mask, bool following, double floor = -1, Hits* hits = nullptr, Node* onward = nullptr) {
    u32 live = m->st.live & mask;
    double calm = plain(built(m, 0));
    if (tooBig && rushed) { tooBig = false; calm = 0; }
    if (tooBig) return 0;
    if (calm <= 0) { if (onward) *onward = built(m, live); return 0; }
    double cost = 1;
    Hit slowed[NT]; int ns = 0;
    for (int i = 0; i < m->n; i++) {
        const Ask& a = m->asks[i];
        if (!(mask >> a.threat & 1)) continue;
        // how much has to be left after it for this to get above floor: with less, there's no need to know how much
        double enough = floor > 0 ? max(0.0, (floor / (cost * calm) - (1 - a.p)) / a.p - 1e-9) : 0;
        enough = min(enough, 0.999 - 1e-9);  // keeping 0.999 or more counts as losing nothing (below), so that's always enough
        double kept = min(1.0, recover(m, a, enough * calm) / calm);
        if (tooBig) { if (!rushed) return 0; tooBig = false; kept = assume; }
        if (kept <= enough && enough > 0) return min(floor, cost * calm * (1 - a.p + a.p * enough));
        if (kept <= 0) {
            cost *= 1 - a.p;
            if (hits) hits->h[hits->n++] = {a.p, 0, a.threat};
            live &= ~(1u << a.threat);
            if (cost * calm <= floor) return cost * calm;
        } else if (kept < 0.999) slowed[ns++] = {a.p, kept, a.threat};
    }
    auto rate = [&](const Node& n, double f) { return following ? follow(n) : score(n, f, mask); };
    Node on = built(m, live);
    double value = rate(on, max(0.0, floor / cost));
    if (tooBig) return 0;
    if (cost * value <= floor) return cost * value;
    if (ctx->names <= CAREFUL) {
        u32 left = live; double factor = 1;
        for (int i = 1; i < ns; i++) for (int j = i; j > 0 && slowed[j].p * (slowed[j].kept - 1) < slowed[j - 1].p * (slowed[j - 1].kept - 1); j--) { Hit t = slowed[j]; slowed[j] = slowed[j - 1]; slowed[j - 1] = t; }
        for (int i = 0; i < ns; i++) {  // they can also hold it for a better moment: whichever is worse for you
            const Hit& h = slowed[i];
            u32 fewer = left & ~(1u << h.threat);
            Node after = built(m, fewer);
            double f = factor * (1 - h.p + h.p * h.kept), v = rate(after, max(0.0, floor / (cost * f))) * factor * (1 - h.p + h.p * h.kept);
            if (tooBig) return 0;
            if (v < value) {
                value = v; on = after; left = fewer; factor = f;
                if (hits) hits->h[hits->n++] = h;
                if (cost * value <= floor) return cost * value;
            }
        }
    } else if (ns) {  // too many to try each: all of them now, or all of them later
        u32 fewer = live;
        double f = 1;
        for (int i = 0; i < ns; i++) { fewer &= ~(1u << slowed[i].threat); f *= 1 - slowed[i].p + slowed[i].p * slowed[i].kept; }
        Node after = built(m, fewer);
        double v = rate(after, max(0.0, floor / (cost * f)));
        if (tooBig) return 0;
        for (int i = 0; i < ns; i++) v *= 1 - slowed[i].p + slowed[i].p * slowed[i].kept;
        if (v < value) { value = v; on = after; if (hits) for (int i = 0; i < ns; i++) hits->h[hits->n++] = slowed[i]; }
    }
    if (onward) *onward = on;
    return cost * value;
}
// Your chance with the best line, against the unseen cards in `mask`. It's exact if it's above floor. If it isn't, this gives
// up as soon as it knows, and returns a number no higher than floor that the chance can't be above
static double score(const Node& n, double floor, u32 mask) {
    switch (n.kind) {
    case END: return 0;
    case MAYBE: {
        u32 mark = used;
        bool any = false;
        for (int i = 0; i < n.mb->n; i++) any |= mask >> n.mb->asks[i].threat & 1;
        double v = any ? maybe(n.mb, mask, false, floor) : score(built(n.mb, n.mb->st.live & mask), floor, mask);
        used = mark;
        return v;
    }
    case OR: {
        double best = floor, most = 0;
        eachKid(n, [&](const Node& k, int) {
            double top = plain(k, goal - 1e-9);
            if (tooBig || top <= 0) return tooBig;
            double v = top <= best ? top : score(k, best, mask);
            if (v > best) best = v; else most = max(most, v);
            return tooBig;
        });
        return best > floor ? best : min(most, floor);
    }
    case AND:
    case SHUF: {
        double worst = 1; bool any = false;
        eachKid(n, [&](const Node& k, int) {
            double v = score(k, floor, mask);
            worst = any ? min(worst, v) : v; any = true;
            return tooBig || worst <= floor;
        });
        return worst;
    }
    case YOU: break;
    }
    if (IS(*n.st, WON)) return enoughLeft(*n.st) ? ctx->keeps[n.st->turn] : 0;
    double top = plain(n, floor);
    if (tooBig) return 0;
    if (top <= floor) return floor;
    if (!(n.st->live & mask)) return top;
    State s = *n.st;
    s.live &= mask;
    bool fresh;
    Entry* e = slot(hash(norm(s), S_SCORE | (u64)goalTurn << 8), bits(-2.0), &fresh);
    if (!fresh) {  // an answer from before, or (below zero) a most it could be
        double v = real(e->v);
        if (v >= 0) return v;
        if (-v <= floor) return -v;
    }
    if (++nodes > limit || !room()) { tooBig = true; return 0; }
    u64 before = e->v;
    e->v = bits(0.0);  // guards against loops
    u32 mark = used;
    double best = floor, most = 0;
    moves(s, [&](const Node& k) {
        if (tooBig) return true;
        double t = plain(k, goal - 1e-9);
        if (tooBig || t <= 0) return tooBig;
        double v = t <= best ? t : score(k, best, mask);
        if (v > best) best = v; else most = max(most, v);
        return tooBig || best >= top;
    });
    used = mark;
    if (tooBig) { e->v = before; return 0; }
    double v = best > floor ? best : min(most, floor);
    e->v = bits(best > floor ? v : -v);
    return v;
}
static double known(const Node& n, u32 mask, double floor = 0) {
    double v = mask ? score(n, floor, mask) : plain(n, floor);
    if (tooBig && rushed) { tooBig = false; return 0; }
    return tooBig ? 0 : v;
}
static bool hasLive(const Node& n) {
    if (n.kind == YOU) return n.st->live;
    if (n.kind == END) return false;
    return n.kind == MAYBE || eachKid(n, [](const Node& k, int) { return hasLive(k); });
}
INLINE int taste(const Node& n) {  // sorts moves that are equally good: see Checker.taste
    int rank = n.tag & T_PLAY ? 0 : n.tag & T_ORACLE ? (n.tag & T_CAVERN ? 1 : 2) : 3;
    return (n.tag & T_THEM ? 16 : 0) + (n.tag & T_CRACK ? 8 : 0) + (n.tag & T_PAY2 ? 4 : 0) + rank;
}
static Node listMoves(const State& s) { Kids k(16); moves(s, [&](const Node& n) { k.add(n); return false; }); return k.done(OR); }
static void byTaste(const Node& all, u16* order) {
    for (int i = 0; i < all.n; i++) {
        int j = i;
        for (; j > 0 && taste(all.kids[order[j - 1]]) > taste(all.kids[i]); j--) order[j] = order[j - 1];
        order[j] = i;
    }
}
// Your best move or choice with `keep` in mind: its number, or -1 if they all lose
static int choose(const Node& n, Node* child) {
    double target = known(n, keep);
    if (tooBig || target <= 0) return -1;
    Node all = n.kind == YOU ? listMoves(*n.st) : n;
    u16* order = alloc<u16>(all.n);
    byTaste(all, order);
    for (int i = 0; i < all.n; i++) {
        const Node& k = all.kids[order[i]];
        if (goal > 0 && hasLive(k)) {
            double calm = rushed ? known(k, keep) : plain(k, goal - 1e-9);
            if (tooBig) return -1;
            if (calm < goal - 1e-9) continue;
        }
        double v = known(k, keep, target - 1e-9);
        if (tooBig) return -1;
        if (v >= target - 1e-12) { *child = k; return order[i]; }
    }
    return -1;
}
static double follow(const Node& n) {  // how the line that's best against `keep` does against everything they might have
    switch (n.kind) {
    case END: return 0;
    case AND:
    case SHUF: {
        double worst = 1; bool any = false;
        eachKid(n, [&](const Node& k, int) { double v = follow(k); worst = any ? min(worst, v) : v; any = true; return tooBig; });
        return worst;
    }
    case MAYBE: { u32 mark = used; double v = maybe(n.mb, ~0u, true); used = mark; return v; }
    case YOU:
        if (IS(*n.st, WON)) return enoughLeft(*n.st) ? ctx->keeps[n.st->turn] : 0;
        if (!n.st->live) return known(n, 0);
        break;
    case OR: break;
    }
    Entry* e = nullptr;
    if (n.kind == YOU) {
        bool fresh;
        e = slot(hash(norm(*n.st), S_FOLLOW | (u64)goalTurn << 8 | (u64)rushed << 12 | (u64)(assume > 0) << 13 | (u64)keep << 16), bits(-1.0), &fresh);
        if (!fresh && real(e->v) >= 0) return real(e->v);
    }
    u32 mark = used;
    Node child;
    double v = choose(n, &child) >= 0 ? follow(child) : 0;
    used = mark;
    if (tooBig) return 0;
    if (e) e->v = bits(v);
    return v;
}

// --- the line itself ----------------------------------------------------------------------------------------
struct Step { i32 pick; u32 live; i32 hits; };  // pick -1: they could have used an unseen card. `hits` of them cost you
struct Spot { bool main, ready; i8 life; u8 turn, given; };  // ready: their Show and Tell would win you the game. given: turns they've had, like turns_given()
struct Line {
    Step step[300]; int n = 0;
    Hits hits;
    Spot spot[120]; int ns = 0;
    u8 at[8]; int times = 0;  // how many times it aims Thought Scour at them, and how many turns they'd had by then
    bool won = false;
};
static double enoughLife;
static u32 briefRun;
struct Cost { int life, steps; };
INLINE bool less(Cost a, Cost b) { return a.life != b.life ? a.life < b.life : a.steps < b.steps; }
static const Cost NEVER = {99, 999};
static Cost shortest(const Node& n, const Node& wary, int* pick);

static int reply(const Node& n) {  // the opponent's best answer, or the worst shuffle. Among equals, their card first
    int at = 0; double worst = 2;
    eachKid(n, [&](const Node& k, int i) { double v = follow(k); if (v < worst) { worst = v; at = i; } return tooBig; });
    return at;
}
static Node kidAt(const Node& n, int i) {
    if (n.kind != SHUF) return n.kids[i];
    Node r = LOSE;
    eachKid(n, [&](const Node& k, int j) {
        if (j != i) return false;
        r = k;
        return true;
    });
    // eachKid drops the memory after its last step: put the position somewhere that lasts
    if (r.kind == YOU) { State s = *r.st; Node c = you(s); c.tag = r.tag; return c; }
    if (r.kind == OR) { State a = *r.kids[0].st, b = *r.kids[1].st; Kids k(2); k.add(you(a)); k.add(you(b)); Node c = k.done(OR); c.tag = r.tag; return c; }
    return r;
}
static Node settle(Node n) {  // past the points where they could have used an unseen card but didn't
    while (n.kind == MAYBE) n = built(n.mb, n.mb->st.live);
    return n;
}
static void line(Node n, Line& out, bool brief) {
    Node wary = n;
    while (!tooBig && out.n < 299 && out.ns < 119) {
        if (n.kind == END) return;
        if (n.kind == YOU) {
            const State& s = *n.st;
            out.spot[out.ns++] = {(bool)IS(s, MAIN), s.hand.has(C_Thassas_Oracle) && s.ln <= s.devotion + 2, s.life, s.turn, (u8)(s.turn + (IS(s, ENDSTEP) ? 1 : 0))};
            if (IS(s, WON)) { out.won = true; return; }
        }
        if (n.kind == YOU || n.kind == OR) {
            int i; Node child = LOSE;
            if (brief) {
                shortest(n, wary, &i);
                if (i < 0 || tooBig) return;
                wary = settle(wary);
                child = n.kind == YOU ? listMoves(*n.st).kids[i] : n.kids[i];
                wary = wary.kind == YOU ? listMoves(*wary.st).kids[i] : wary.kids[i];
            } else if ((i = choose(n, &child)) < 0) return;
            out.step[out.n++] = {i, 0, 0};
            if (child.tag & T_THEM && out.times < 8) out.at[out.times++] = out.spot[out.ns - 1].given;
            n = child;
        } else if (n.kind == MAYBE) {
            int had = out.hits.n;
            Node on = LOSE;
            maybe(n.mb, ~0u, true, -1, &out.hits, &on);
            // what's still live is whatever the next position was built with
            u32 live = n.mb->st.live;
            for (int i = had; i < out.hits.n; i++) live &= ~(1u << out.hits.h[i].threat);
            out.step[out.n++] = {-1, live, out.hits.n - had};
            n = on;
        } else {
            int i = reply(n);
            out.step[out.n++] = {i, 0, 0};
            if (brief) wary = kidAt(settle(wary), i);
            n = kidAt(n, i);
        }
    }
}
// Life the line costs you is life they don't have to take: how much of your chance is left
static double lifeCost(const Line& l, int* paid = nullptr) {
    int ignore;
    if (!paid) paid = &ignore;
    *paid = 0;
    if (!l.ns) return 1;
    int theirs = 0;
    for (int i = 0; i + 1 < l.ns; i++) if (l.spot[i].main && !l.spot[i + 1].main) theirs += l.spot[i].life - l.spot[i + 1].life;
    int turn = l.spot[l.ns - 1].turn, turns = turn - ctx->firstTurn, p = l.spot[0].life - l.spot[l.ns - 1].life - theirs;
    if (p <= 0 || turns <= 0) return 1;
    *paid = p;
    return min(1.0, ctx->keepsPaid[turns][min(p, PAID - 1)] / ctx->keeps[turn]);
}
static double scoured(const Line& l) {  // engine.scoured: what the cards it puts in their graveyard multiply its chance by
    double c = 1;
    for (int i = 0; i < l.times; i++) { int end = l.spot[l.ns - 1].turn; c *= ctx->scoured[end - ctx->firstTurn][max(0, end - l.at[i])]; }
    return c;
}
static double worth(const Line& l) {  // engine.line_worth: what those and being ready for their Show and Tell multiply its chance by
    int ready = 0;
    for (int i = 0; i + 1 < l.ns; i++) if (l.spot[i].main && !l.spot[i + 1].main) ready = l.spot[i].ready ? ready + 1 : 0;
    int turns = l.ns ? l.spot[l.ns - 1].turn - ctx->firstTurn : 0;
    return lifeCost(l) * scoured(l) * (ready && turns > 0 ? ctx->gain[turns][min(ready, turns)] : 1.0);
}

struct Result { double chance, bound; bool rushed; };
static Line best, trial;
static void start(double* g, const Node& root) {  // the fastest win, which this pile's line has to match
    nodes = 0;
    *g = plain(root, 0, ctx->last);
    goalTurn = 0;
    for (int t = ctx->firstTurn; t <= ctx->last; t++) if (ctx->keeps[t] == *g) { goalTurn = t; break; }
    nodes = 0;
}
static Result oneLine(const Node& root, int turn = -1) {  // Checker.one_line, or only for a win on this turn. The line it settles on is in `best`
    Result r = {0, 1, false};
    keep = 0; rushed = false; tooBig = false; goal = 0;
    double g;
    if (turn < 0) start(&g, root);
    else { nodes = 0; g = wins(root, turn) ? ctx->keeps[turn] : 0; goalTurn = turn; nodes = 0; }
    if (tooBig) { r.rushed = true; return r; }
    goal = g;
    if (goal <= 0) return r;
    bool have = false;
    while (true) {
        double chance = follow(root), most = tooBig ? 0 : known(root, keep);
        trial = Line();
        if (!tooBig) line(root, trial, false);
        if (tooBig) {
            tooBig = false;
            r.rushed = true;
            if (have) return r;
            if (rushed) return r;
            rushed = true;  // out of time: count anything it hasn't worked out as a loss
            assume = 0;
            continue;
        }
        double raw = chance;
        chance *= worth(trial);
        if (!rushed) r.bound = min(r.bound, most);
        if (!have || chance > r.chance) { r.chance = chance; best = trial; have = true; }
        double weight[NT] = {}; bool any = false;
        for (int i = 0; i < trial.hits.n; i++) {
            const Hit& h = trial.hits.h[i];
            if (keep >> h.threat & 1) continue;
            weight[h.threat] = h.p * (1 - h.kept); any = true;
        }
        if (!rushed && (raw >= most - 0.003 || !any)) r.bound = r.chance;  // nothing beats this line
        if (rushed || r.bound == r.chance) { rushed = false; return r; }
        for (int k = 0; k < 2; k++) {
            int at = -1;
            for (int t = 0; t < NT; t++) if (weight[t] > 0 && (at < 0 || weight[t] > weight[at])) at = t;
            if (at >= 0) { keep |= 1u << at; weight[at] = 0; }
        }
    }
}
// The most that being ready for their Show and Tell could multiply a chance by, when `g` is what goes with the turn it wins on
INLINE double mostGain(double g) {
    if (ctx->mostGain <= 1) return 1;
    for (int t = ctx->firstTurn; t <= ctx->last; t++) if (ctx->keeps[t] == g) return ctx->gain[t - ctx->firstTurn][t - ctx->firstTurn];
    return ctx->mostGain;
}
// Checker.best_line: if the best line aims Thought Scour at them, look again for one that wins as fast and doesn't. And while it costs
// life, look again for one that wins as fast and pays less. With a floor, only for a pile that needs it to get above that, and could:
// one that's already above it gets the full look when it's on the list
static Result bestLine(const Node& root, double floor = 0) {
    static Line was;
    low = ANY_LIFE; shun = false;
    Result r = oneLine(root);
    int foundLow = low, paid; bool foundShun = false;
    auto going = [&]() { return r.chance > 0 && best.won && !r.rushed; };
    auto matters = [&](double cost) { return cost < 1 && r.chance / cost > floor && !(floor > 0 && r.chance > floor); };
    auto better = [&](int l, bool s) {  // look again within these limits, and keep what that finds if it's better
        u32 keepWas = keep; double goalWas = goal; int turnWas = goalTurn, turn = best.spot[best.ns - 1].turn;
        was = best; low = l; shun = s;
        Result t = oneLine(root, turn);
        if (t.chance > r.chance + 1e-9 && best.won && best.spot[best.ns - 1].turn == turn) { r = t; foundLow = l; foundShun = s; return true; }
        best = was; keep = keepWas; goal = goalWas; goalTurn = turnWas;
        return false;
    };
    if (going() && matters(scoured(best))) better(ANY_LIFE, true);
    while (going()) {
        double cost = lifeCost(best, &paid);
        if (paid <= 0 || !matters(cost) || !better(root.st->life - paid, foundShun)) break;
    }
    rushed = tooBig = false;
    low = foundLow; shun = foundShun;  // for tidy()
    if (!r.rushed) r.bound = r.chance;
    return r;
}
// Could any line do better than `floor`? A quick no: it only counts the first few of `watch`, the cards that have hurt most.
// One of them is often enough to rule a pile out, and that's much quicker than all of them at once
static bool beats(const Node& root, double floor, const u8* watch, int n) {
    keep = 0; rushed = false; tooBig = false; low = ANY_LIFE; shun = false;
    double g;
    goal = 0;
    start(&g, root);
    if (tooBig) { tooBig = false; return true; }
    goal = g;
    floor /= mostGain(g);
    if (goal <= floor) return false;
    u32 mask = 0;
    for (int i = 0; i < n; i++) {
        mask |= 1u << watch[i];
        if (i == 1 && n > 2) continue;  // one, then three
        double v = known(root, root.st->live & mask, floor);
        if (tooBig) { tooBig = false; return true; }
        if (v <= floor) return false;
    }
    return true;
}

// The tidiest of the best lines: see Checker.shortest
static Cost shortest(const Node& n, const Node& wary0, int* pick) {
    *pick = -1;
    if (n.kind == END || tooBig) return NEVER;
    if (n.kind == MAYBE) {
        Node on = LOSE;
        maybe(n.mb, ~0u, true, -1, nullptr, &on);
        return tooBig ? NEVER : shortest(on, wary0, pick);
    }
    int ignore;
    u32 mark = used;
    Node wary = settle(wary0);
    if (n.kind == AND || n.kind == SHUF) {
        int i = reply(n);
        if (tooBig) return NEVER;
        Cost c = shortest(kidAt(n, i), kidAt(wary, i), &ignore);
        used = mark;
        return c;
    }
    Entry* e = nullptr;
    if (n.kind == YOU) {
        if (IS(*n.st, WON)) return {max(0, (int)enoughLife - n.st->life), 0};
        Key a = hash(*n.st, S_BRIEF | (u64)briefRun << 8), b = hash(*wary.st, S_BRIEF);
        bool fresh;
        e = slot({a.a ^ b.b * 3, a.b + b.a * 2}, 0, &fresh);
        if (!fresh) { *pick = (int)(e->v >> 32) - 1; return e->v ? Cost{(int)(e->v >> 16 & 0xFFFF), (int)(e->v & 0xFFFF)} : NEVER; }
        if (++nodes > limit || !room()) { tooBig = true; return NEVER; }
        e->v = (u64)NEVER.life << 16 | NEVER.steps;  // guards against loops
    }
    Node all = n.kind == YOU ? listMoves(*n.st) : n, dark = wary.kind == YOU ? listMoves(*wary.st) : wary;
    double target = known(n, keep), onward = tooBig ? 0 : follow(n);
    u16* order = alloc<u16>(all.n);
    double* safe = alloc<double>(all.n);
    double safest = 0;
    byTaste(all, order);
    for (int i = 0; i < all.n; i++) {
        safe[i] = -1;
        if (tooBig || target <= 0 || i >= dark.n) continue;
        const Node& k = all.kids[i];
        if (goal > 0 && hasLive(k) && plain(k, goal - 1e-9) <= 0) continue;
        if (known(k, keep, target - 1e-9) >= target - 1e-12 && !tooBig && follow(k) >= onward - 1e-12) { safe[i] = follow(dark.kids[i]); safest = max(safest, safe[i]); }
    }
    Cost low = NEVER;
    for (int j = 0; j < all.n && !tooBig; j++) {
        int i = order[j];
        if (safe[i] < 0 || safe[i] < safest - 1e-9) continue;
        Cost c = shortest(all.kids[i], dark.kids[i], &ignore);
        c.steps += all.kids[i].tag & T_THEM ? DETOUR : !(all.kids[i].tag & T_SILENT);
        if (less(c, low)) { low = c; *pick = i; }
    }
    used = mark;
    if (tooBig) { if (e) e->a = 0; return NEVER; }
    if (e) e->v = (u64)(*pick + 1) << 32 | (u64)low.life << 16 | low.steps;
    return low;
}
static void tidy(const Node& root, double chance) {  // leaves the line to show in `best`
    if (rushed || chance <= 0 || !best.won) return;
    enoughLife = best.spot[best.ns - 1].life;
    u32 before = keep;
    const u32 tries[2] = {root.st->live, before};
    for (u32 k : tries) {
        keep = k; nodes = 0; tooBig = false; briefRun++;
        trial = Line();
        line(root, trial, true);
        if (!tooBig && trial.won) {
            double v = follow(root) * worth(trial);
            if (!tooBig && v - chance < 1e-9 && chance - v < 1e-9) { best = trial; break; }
        }
    }
    tooBig = false;
    keep = before;
}

static int points(const Line& l) {  // the score out of 100, as engine._parts adds it up
    double c = ctx->keeps[l.spot[l.ns - 1].turn] * worth(l);
    for (int i = 0; i < l.hits.n; i++) c *= 1 - l.hits.h[i].p + l.hits.h[i].p * l.hits.h[i].kept;
    double x = c * 100, down = __builtin_floor(x), part = x - down;
    int r = (int)down + (part > 0.5 || (part == 0.5 && (int)down % 2));  // the way Python rounds
    return max(1, r);
}

// --- talking to the outside ---------------------------------------------------------------------------------
alignas(16) static u8 io[1 << 17];
EXPORT u8* buffer() { return io; }
EXPORT void setLimit(int n) { limit = n; }

EXPORT void load(int which) {  // a board from fast.pack()
    Ctx& c = boards[which];
    const i32* p = (const i32*)io;
    State s;
    __builtin_memset(&s, 0, sizeof s);
    if (*p++) s.flags |= MAIN;
    int pre = *p++;
    s.flags |= pre == 1 ? UPKEEP : pre == 2 ? ENDSTEP : 0;
    if (*p++) s.flags |= LANDDROP;
    s.life = *p++; s.storm = *p++; s.turn = *p++; s.held = *p++; s.mana = *p++;
    static const u16 seen[5] = {CRYPT, ONCE, STRIP, STRIPHAND, RAGAVAN};
    for (u16 f : seen) if (*p++) s.flags |= f;
    s.flags += *p++ * DRS;
    s.shaman = p[0] << SR | p[1] << ST; p += 2;
    s.ogy = *p++;
    c.chalice = *p++; c.moon = *p++; c.leyline = *p++; c.maxSpells = *p++; c.last = *p++; c.maxTurn = *p++; c.oppLands = *p++; c.firstTurn = *p++; c.oppHand = *p++; c.shamanComing = *p++; c.heldCost = *p++; c.heldHard = *p++;
    c.live = *p++; c.names = *p++;
    for (int i = 0; i < NT; i++) c.cost[i] = *p++;
    for (int i = 0; i < NC; i++) for (int n = *p++; n-- > 0;) s.hand.add(i);
    for (int i = 0; i < NC; i++) for (int n = *p++; n-- > 0;) s.gy.add(i);
    for (int t = 0; t < 2; t++) for (int i = 0; i < NL; i++) s.lands += (u64)*p++ << (6 * i + 3 * t);
    for (int t = 0; t < 2; t++) for (int i = 0; i < NM; i++) s.mox += (u64)*p++ << (6 * i + 3 * t);
    for (int i = 0; i < NO; i++) for (int n = *p++; n-- > 0;) addTheirs(s, i);
    if ((p - (const i32*)io) & 1) p++;
    s.live = c.live;
    c.start = s;
    const double* d = (const double*)p;
    for (double& x : c.keeps) x = *d++;
    for (auto& a : c.keepsPaid) for (double& x : a) x = *d++;
    for (auto& a : c.gain) for (double& x : a) x = *d++;
    c.mostGain = *d++;
    for (auto& a : c.scoured) for (double& x : a) x = *d++;
    for (auto& a : c.chance) for (auto& b : a) for (double& x : b) x = *d++;
    for (auto& a : c.again) for (auto& b : a) for (auto& e : b) for (double& x : e) x = *d++;
    forget();
}
static Node root(const u8* pile) {
    used = 0;
    State s = ctx->start;
    for (int i = 0; i < 5; i++) s.lib[i] = pile[i];
    s.ln = 5;
    anyVeil = s.hand.has(C_Veil_of_Summer); anyPush = s.hand.has(C_Fatal_Push);
    anyShaman = s.hand.has(C_Deathrite_Shaman) || s.gy.has(C_Deathrite_Shaman) || s.shaman;
    for (int i = 0; i < 5; i++) { anyVeil |= pile[i] == C_Veil_of_Summer; anyPush |= pile[i] == C_Fatal_Push; anyShaman |= pile[i] == C_Deathrite_Shaman; }
    return you(s);
}

// Score one pile (its cards as bytes at the start of the buffer) and choose its line. Written back, as whole numbers: 0 fails,
// 1 works, 2 out of time; the score; did it run out of time weighing what they might have; how many steps; then each step
// (pick, live, hits), then a gap, then each hit's (threat, chance x 2^30, what's left x 2^30). Then two doubles: the chance and its bound.
EXPORT int check(int which, int tidied) {
    u8 pile[5];
    for (int i = 0; i < 5; i++) pile[i] = io[i];
    ctx = &boards[which];
    useTable(BIG);
    if (filled > slots / 2) forget();
    i32* o = (i32*)io;
    rushed = tooBig = false; nodes = 0; goal = 0; low = ANY_LIFE; shun = false;
    Node r = root(pile);
    double v = plain(r, 0, ctx->last);
    o[0] = tooBig ? 2 : v > 0; o[1] = o[2] = o[3] = 0;
    if (o[0] != 1) return o[0];
    Result b = bestLine(r);
    if (b.chance <= 0 || !best.won) { o[0] = 2; return 2; }
    o[1] = points(best); o[2] = b.rushed;
    if (tidied && !b.rushed) tidy(r, b.chance);
    o[3] = best.n; o[4] = best.hits.n; o[5] = best.spot[best.ns - 1].turn;
    i32* q = o + 6;
    for (int i = 0; i < best.n; i++) { *q++ = best.step[i].pick; *q++ = best.step[i].live; *q++ = best.step[i].hits; }
    if ((q - o) & 1) *q++ = 0;
    double* d = (double*)q;
    *d++ = b.chance; *d++ = b.bound;
    for (int i = 0; i < best.hits.n; i++) { *d++ = best.hits.h[i].threat; *d++ = best.hits.h[i].p; *d++ = best.hits.h[i].kept; }
    return 1;
}

// --- going through the piles --------------------------------------------------------------------------------
struct Kinds { u8 card[8]; int n; bool core; };
static Kinds kinds[NC];
static int nkinds, ncore, coreAt[NC], moxKind, knownN, left[NC];
static bool needOracle;
static u32 seed;
enum { KNOWNS = 128 };
static u8 knownPiles[KNOWNS][5], bestKnown[5];
static double bestKnownScore;
static int me, crew;
static double floorNow;   // the list's worst score less one, out of 100
static double bestNow;
static double hurt[NT];
enum { TIES = 20 };  // how many piles tied for the best score each worker tests for the tie-break
static int tiedAt, ties;
static u64 tried;
static int unsure;
enum Stage { KNOWN, MOXES, CORES, ALL, DONE };
static int stage;
static u64 at, total, stride, offset;
static u8 climbing[5]; static double climbScore; static int climbAt = -1, climbCost;
enum { FINDS = 256, SEENPILES = 1 << 17 };
struct Find { u8 pile[5], total, held, turn; };
static Find finds[FINDS]; static int nfinds;
static u32 seenPile[SEENPILES]; static float seenScore[SEENPILES];
static int breakers;                  // how many cards ties are tested against
static double tieWeight[BREAKERS + 1];  // how much each one counts
static double tieTop; static int tieSeen[BREAKERS + 1];  // the best tie-break at this score so far, and the best score against each card
static int tieCost;                   // and the least mana a pile with that tie-break costs
static int costOf(const u8* pile) { int n = 0; for (int c = 0; c < 5; c++) n += CMV[pile[c]]; return n; }  // engine.pile_cost
static void climbFrom(const u8* pile, double score) { for (int c = 0; c < 5; c++) climbing[c] = pile[c]; climbScore = score; climbCost = costOf(pile); climbAt = 0; }

static u64 gcd(u64 a, u64 b) { while (b) { u64 t = a % b; a = b; b = t; } return a; }
static void begin(int s) {  // the piles of a stage are visited once each, in a scattered order that every worker shares
    stage = s; at = me;
    u64 c = ncore, k = nkinds;
    total = s == KNOWN ? (me ? 0 : knownN) : s == MOXES ? (moxKind >= 0 ? 4 * c * c * c * c : 0) : s == CORES ? c * c * c * c * c : s == ALL ? k * k * k * k * k : 0;
    if (s == KNOWN) at = 0;
    if (s == MOXES && bestKnownScore > 0) climbFrom(bestKnown, bestKnownScore);
    u64 r = (seed + s) * 0x9E3779B97F4A7C15ull;
    r ^= r >> 31;
    stride = total > 3 ? total / 3 + r % (total - total / 3) : 1;
    while (total > 1 && gcd(stride, total) != 1) stride++;
    offset = total ? (r >> 20) % total : 0;
}
EXPORT void plan(int worker, int workers) {  // what to search, from fast.pack_search()
    const i32* p = (const i32*)io;
    nkinds = *p++;
    for (int i = 0; i < nkinds; i++) {
        kinds[i].n = *p++;
        int kept = 0;
        for (int j = 0; j < kinds[i].n; j++, p++) if (kept < 8) kinds[i].card[kept++] = *p;
        kinds[i].n = kept;
    }
    for (int& l : left) l = *p++;
    ncore = 0;
    for (int i = 0; i < nkinds; i++) if ((kinds[i].core = *p++)) coreAt[ncore++] = i;
    moxKind = *p++; needOracle = *p++; seed = *p++; knownN = min(*p++, (int)KNOWNS); bestKnownScore = 0;
    for (int i = 0; i < knownN; i++) for (int j = 0; j < 5; j++) knownPiles[i][j] = *p++;
    me = worker; crew = max(1, workers);
    tried = 0; unsure = 0; nfinds = 0; tiedAt = ties = 0; bestNow = floorNow = 0; climbAt = -1;
    for (double& h : hurt) h = 0;
    for (u32& k : seenPile) k = 0;
    begin(KNOWN);
}
static bool deal(const int* pick, u8* pile) {  // real cards for a pile of kinds, if the deck has enough of them
    int spent[NC] = {};
    for (int i = 0; i < 5; i++) {
        const Kinds& k = kinds[pick[i]];
        int c = -1;
        for (int j = 0; j < k.n && c < 0; j++) if (left[k.card[j]] > spent[k.card[j]]) c = k.card[j];
        if (c < 0) return false;
        spent[c]++; pile[i] = c;
    }
    return true;
}
static bool legal(const u8* pile) {
    int n[NC] = {};
    for (int i = 0; i < 5; i++) if (++n[pile[i]] > left[pile[i]]) return false;
    return true;
}
// A pile's score out of 100: a quick look at whether it wins, then a full one if it could make the list
static double look(const u8* pile, Find* f) {
    f->total = 0;
    ctx = &boards[0];
    if (filled > slots / 2) forget();
    overflowed = rushed = tooBig = false; nodes = 0; goal = 0; low = ANY_LIFE; shun = false;
    Node r = root(pile);
    double v = plain(r, 0, ctx->last);
    if (tooBig) return -1;
    v *= 100 * mostGain(v);
    if (v <= floorNow + 0.5) return v;
    u8 watch[3]; int n = 0;
    double w[NT];
    for (int t = 0; t < NT; t++) w[t] = hurt[t];
    for (int k = 0; k < 3; k++) { int m = 0; for (int t = 1; t < NT; t++) if (w[t] > w[m]) m = t; if (w[m] > 0) watch[n++] = m; w[m] = 0; }
    if (floorNow > 0 && n && !beats(r, floorNow / 100, watch, n)) return floorNow;
    used = 0; r = root(pile);
    Result b = bestLine(r, max(floorNow / 100, 1e-9));
    if (b.chance <= 0 || !best.won) return b.rushed ? -1 : 0;
    int total = points(best);
    for (int i = 0; i < best.hits.n; i++) hurt[best.hits.h[i].threat] += best.hits.h[i].p * (1 - best.hits.h[i].kept);
    if (total > floorNow) {
        *f = {{pile[0], pile[1], pile[2], pile[3], pile[4]}, (u8)total, 255, best.spot[best.ns - 1].turn};
        int cost = costOf(pile);
        if (total > tiedAt) { tiedAt = total; ties = 0; tieTop = 0; tieCost = 99; for (int& n : tieSeen) n = 0; }
        // Once enough of them have been tested, only ones with cheaper cards than the best of those are worth it: see Solver._rank
        if (breakers && !overflowed && total == tiedAt && total >= bestNow && ties < TIES * breakers * (cost < tieCost ? 3 : 1)) {
            double sum = 0, all = 0; bool in = true;
            for (int i = 1; i <= breakers; i++) all += tieWeight[i];
            for (int i = 1; i <= breakers && in; i++) {
                ctx = &boards[i]; ties++;
                rushed = tooBig = false; nodes = 0; goal = 0;
                Result e = bestLine(root(pile));
                int got = e.chance > 0 && best.won ? points(best) : 0;
                tieSeen[i] = max(tieSeen[i], got);
                sum += tieWeight[i] * got;
                double most = sum;  // it won't be the best one any more: leave it untested and try another
                for (int j = i + 1; j <= breakers; j++) most += tieWeight[j] * max(total, tieSeen[j]);
                in = i == breakers || most >= tieTop;
            }
            if (in) {
                f->held = (u8)(2.5 * sum / all + 0.5);  // 0 to 250
                tieCost = sum > tieTop ? cost : min(tieCost, cost);
                tieTop = max(tieTop, sum);
            }
            ctx = &boards[0];
        }
    }
    return b.chance * 100;
}
static double rate(const u8* pile) {
    u32 key = 1;
    for (int i = 0; i < 5; i++) key = key << 6 | pile[i];
    u32 h = key * 2654435761u >> 15;
    if (seenPile[h] == key) return seenScore[h];
    tried++;
    Find f;
    useTable(SMALL);
    double v = look(pile, &f);
    if (overflowed) { useTable(BIG); v = look(pile, &f); }
    rushed = tooBig = false;
    if (v < 0) { unsure++; v = 0; }
    if (f.total && nfinds < FINDS) { finds[nfinds++] = f; bestNow = max(bestNow, (double)f.total); }
    seenPile[h] = key;
    seenScore[h] = v;
    return v;
}
static bool nextPile(u8* pile) {  // the next one this worker has to look at
    int o = C_Thassas_Oracle;
    while (stage != DONE) {
        while (at < total) {
            u64 i = (offset + at * stride) % total;
            u64 j = at;
            at += stage == KNOWN ? 1 : crew;
            int pick[5];
            if (stage == KNOWN) {
                for (int c = 0; c < 5; c++) pile[c] = knownPiles[j][c];
                if (legal(pile)) return true;
                continue;
            }
            bool oracle = false, core = true; int moxes = 0, moxAt = 0;
            if (stage == MOXES) {
                int where = i & 3; i >>= 2;
                for (int c = 0; c < 5; c++) {
                    if (c == where) { pick[c] = moxKind; continue; }
                    pick[c] = coreAt[i % ncore]; i /= ncore;
                }
            } else for (int c = 0; c < 5; c++) {
                int m = stage == CORES ? ncore : nkinds;
                pick[c] = stage == CORES ? coreAt[i % m] : (int)(i % m); i /= m;
            }
            for (int c = 0; c < 5; c++) {
                oracle |= kinds[pick[c]].card[0] == o && kinds[pick[c]].n == 1;
                if (pick[c] == moxKind) { moxes++; moxAt = c; } else core &= kinds[pick[c]].core;
            }
            if (needOracle && !oracle) continue;
            if (stage == ALL && core && (moxKind < 0 ? true : !moxes || (moxes == 1 && moxAt < 4))) continue;  // seen already
            if (deal(pick, pile)) return true;
        }
        begin(stage + 1);
    }
    return false;
}
// Look at one more pile. Returns how many finds are waiting (see take), or -1 when there's nothing left to try
EXPORT int step(double floor, double top) {
    floorNow = max(floorNow, floor);
    bestNow = max(bestNow, top);
    u8 pile[5];
    if (climbAt >= 0) {  // improve a good pile one change at a time: swap two cards, or trade one for another
        int i = climbAt++;
        for (int c = 0; c < 5; c++) pile[c] = climbing[c];
        if (i < 10) {
            static const u8 a[10] = {0, 0, 0, 0, 1, 1, 1, 2, 2, 3}, b[10] = {1, 2, 3, 4, 2, 3, 4, 3, 4, 4};
            u8 t = pile[a[i]]; pile[a[i]] = pile[b[i]]; pile[b[i]] = t;
        } else if (i < 10 + 5 * nkinds) pile[(i - 10) % 5] = kinds[(i - 10) / 5].card[0];
        else { climbAt = -1; return nfinds; }
        bool same = true;
        for (int c = 0; c < 5; c++) same &= pile[c] == climbing[c];
        if (same || !legal(pile)) return nfinds;
        double s = rate(pile);
        if (s > climbScore + 0.001 || (s > climbScore - 0.001 && costOf(pile) < climbCost)) climbFrom(pile, s);  // better, or as good with cheaper cards
        return nfinds;
    }
    if (!nextPile(pile)) return nfinds ? nfinds : -1;
    double was = bestNow, s = rate(pile);
    if (stage == KNOWN) {  // only the best of these gets improved, once they've all been looked at
        if (s > bestKnownScore) { for (int c = 0; c < 5; c++) bestKnown[c] = pile[c]; bestKnownScore = s; }
        return nfinds;
    }
    if (s > 0 && s > was - 0.5) climbFrom(pile, s);
    return nfinds;
}
EXPORT void setTieBreak(int n) { breakers = min(n, (int)BREAKERS); }
EXPORT void setTieWeight(int which, double w) { if (which > 0 && which <= BREAKERS) tieWeight[which] = w; }
// The finds so far, eight bytes each at the start of the buffer (pile, score, score if they hold the counterspell, turn), and forget them
EXPORT int take() {
    int n = nfinds;
    __builtin_memcpy(io, finds, sizeof(Find) * n);
    nfinds = 0;
    return n;
}
EXPORT double triedSoFar() { return (double)tried; }
EXPORT int nodesUsed() { return nodes; }
EXPORT int unsureSoFar() { return unsure; }
EXPORT int stageNow() { return stage; }
