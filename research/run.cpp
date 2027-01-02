/* Plays every line of jobs.txt with duel, several at a time, and adds each answer to results.txt.
 * Stop it whenever you like: next time it carries on with the lines that aren't in results.txt yet.
 *   run [how many at once] [jobs file] [results file] [an earlier results file to learn from]        a job is  deck|list|options|games|seed
 * While it plays it shows a page at http://localhost:8777, where you can pick the changes to play. The picks are kept in focus.txt, one on each line. */
#include <algorithm>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cmath>
#include <fstream>
#include <map>
#include <mutex>
#include <set>
#include <string>
#include <thread>
#include <vector>
#ifdef _WIN32
#include <winsock2.h>
#include <windows.h>
#include <shellapi.h>
#define popen _popen
#define pclose _pclose
#ifndef DUEL_EXE
#define DUEL_EXE "duel.exe"
#endif
static const char *DUEL = DUEL_EXE;
#include "speed.h"
#else
#include <arpa/inet.h>
#include <sys/socket.h>
#include <unistd.h>
#define closesocket close
using SOCKET = int;
static const char *DUEL = "./duel";
#endif
#include "page.h"
using str = std::string;
static std::vector<str> split(const str &s, char c) { std::vector<str> o(1); for (char x : s) if (x == c) o.emplace_back(); else o.back() += x; return o; }
static str clean(str s) { while (!s.empty() && (s.back() == '\r' || s.back() == '\n' || s.back() == ' ')) s.pop_back(); return s; }
static str play(const str &job) {
  auto j = split(job, '|'); if (j.size() != 5) return "FAIL not a job";
  for (char c : job) if (!(isalnum((unsigned char)c) || strchr(" -+/|=.'", c))) return "FAIL odd character";
  str cmd = str(DUEL) + " \"" + j[0] + "\" \"" + j[1] + "\" " + j[3] + " " + j[4] + " bits " + j[2], out; char b[65536];
  FILE *p = popen(cmd.c_str(), "r"); if (!p) return "FAIL could not start duel"; size_t n; while ((n = fread(b, 1, sizeof b, p)) > 0) out.append(b, n); pclose(p);
  str a, d; for (auto &l : split(out, '\n')) if (l.compare(0, 4, "BITS") == 0) { auto x = split(clean(l), ','); if (x.size() > 6) (x[3] == "play" ? a : d) = x[5] + "\t" + x[6]; }
  return a.empty() || d.empty() ? "FAIL no answer" : a + "\t" + d; }

/* ---- the scoreboard: every list against the plain one, on the same shuffles, weighted by how common each deck is */
static const char *NAMES[][2] = {{"DRS", "Deathrite"}, {"DT", "Demonic Tutor"}, {"DD", "Doomsday"}, {"Cruise", "Cruise"}, {"BS", "Brainstorm"}, {"Ritual", "Dark Ritual"}, {"FoW", "Force"}, {"Myst", "Mystical"}, {"Scour", "Scour"}, {"Mox", "Chrome Mox"}, {"TS", "Thoughtseize"}, {"Veil", "Veil of Summer"}, {"Bauble", "Vexing Bauble"}, {"Vamp", "Vampiric Tutor"}, {"Narco", "Narcomoeba"}, {"IoK", "Inquisition"}, {"Push", "Push"}, {"Pierce", "Spell Pierce"}, {"Lorien", "Lorien Revealed"}, {"Dig", "Dig Through Time"}, {"Blank", "blank card"}, {"Riddler", "Riddler"}, {"Frog", "Psychic Frog"}, {"Saga", "Jace's Saga"}, {"Pool", "Breeding Pool"}, {"Cavern", "Cavern"}, {"Slick", "Darkslick"}, {"Strand", "Flooded Strand"}, {"Delta", "Polluted Delta"}, {"Tarn", "Scalding Tarn"}, {"Sewers", "Sewers"}, {"Grave", "Watery Grave"}, {"River", "Underground River"}, {"Tomb", "Overgrown Tomb"}, {"Cata", "Verdant Catacombs"}, {"Carpet", "Carpet of Flowers"}};
static str opts(const str &o) { str r; for (auto &w : split(o, ' ')) if (!w.empty() && w != "game1=1" && w != "sb=1") r += (r.empty() ? "" : " ") + w; return r; }
static str title(const str &arm0, const str &o) {      /* "none/Daze-1/Narco+1" becomes "-1 Daze +1 Narcomoeba" */
  str r, tomb = "/Pool-1/Tomb+1/Strand-2/Tarn-2/Cata+4", arm = arm0; size_t at = arm.find(tomb); bool lands = at != str::npos && arm.size() > 5 + tomb.size() - 1 && arm != "none" + tomb; if (lands) arm.erase(at, tomb.size()); auto p = split(arm, '/'); for (size_t i = 1; i < p.size(); i++) { size_t k = p[i].find_first_of("+-"); if (k == str::npos) continue; str c = p[i].substr(0, k); for (auto &n : NAMES) if (c == n[0]) { c = n[1]; break; } r += (r.empty() ? "" : ", ") + p[i].substr(k) + " " + c; }
  if (lands) r = "Tomb lands, " + r; str x = opts(o); for (auto &w : split(x, ' ')) if (!w.empty()) r += (r.empty() ? "" : ", ") + (w == "lurrus=0" ? str("no Lurrus") : w.compare(0, 5, "wait=") == 0 ? "go sooner (" + w + ")" : w); return r.empty() ? "your list" : r; }
struct Sum { double n = 0, d = 0, d2 = 0; }; struct Row { str name; double m, se, n; };
static std::map<str, str> PLAIN;                                     /* deck|seed -> the plain list's games */
static std::map<str, std::map<str, Sum>> SCORE; static std::map<str, double> SHARE; static std::map<str, std::pair<double, double>> OWN;
static void count_in(const str &arm, const str &deck, const str &a, const str &b) { Sum &s = SCORE[arm][deck]; for (size_t i = 0; i < a.size() && i < b.size(); i++) { int d = (b[i] == 'w' || b[i] == 'W') - (a[i] == 'w' || a[i] == 'W'); s.n++; s.d += d; s.d2 += d * d; } }
static std::map<str, std::vector<std::pair<str, str>>> LATER;
static void score(const str &line) {
  auto t = split(line, '\t'); if (t.size() < 4 || !t[1].compare(0, 4, "FAIL")) return; auto j = split(t[0], '|'); if (j.size() != 5 || split(j[1], '/')[0] != "none") return; str g = t[1] + t[3], key = j[0] + "|" + j[4]; SHARE[j[0]] = std::max(SHARE[j[0]], atof(j[3].c_str()));
  if (j[1] == "none" && opts(j[2]).empty()) { if (PLAIN.count(key)) return; PLAIN[key] = g; auto &o = OWN[j[0]]; for (char c : g) o.first += c == 'w' || c == 'W', o.second++; for (auto &w : LATER[key]) count_in(w.first, j[0], g, w.second); LATER.erase(key); }
  else { str arm = title(j[1], j[2]); auto p = PLAIN.find(key); if (p != PLAIN.end()) count_in(arm, j[0], p->second, g); else LATER[key].push_back({arm, g}); } }
static std::vector<Row> table() { std::vector<Row> R; for (auto &a : SCORE) { double m = 0, v = 0, w = 0, n = 0; for (auto &d : a.second) { const Sum &s = d.second; if (s.n < 2) continue; double k = SHARE[d.first], mu = s.d / s.n; m += k * mu; v += k * k * (s.d2 / s.n - mu * mu) / s.n; w += k; n += s.n; } if (w > 0) R.push_back({a.first, 100 * m / w, 196 * std::sqrt(v) / w, n}); } std::sort(R.begin(), R.end(), [](const Row &a, const Row &b) { return a.m > b.m; }); return R; }
/* Stop playing a change once it's clearly behind: after one round if it's down by a point, after three rounds when even the good end of its range is no better than your list.
 * After eight, also when it can't be worth more than a quarter of a point. The time goes to the changes still in the running. */
static double AWAKE = 0;                                              /* games in one round of the whole field */
static bool out_(const Row &r) { double g = AWAKE; if (g <= 0) return false; double hi = r.m + 1.3 * r.se; return (r.n >= g && r.m + r.se < 0 && (r.m < -1 || r.m + 1.8 * r.se < 0)) || (r.n >= 3 * g && hi < 0) || (r.n >= 8 * g && hi < 0.25); }
static std::set<str> STOPPED;
static str MODE = "game1=1";                                         /* or sb=1, games 2 and 3: whichever the jobs use */
static std::set<str> FOCUS, ASKED;                                    /* the changes you picked to play, and ones you asked for, which aren't stopped for you */
static bool COLOR = false;
static str row(const Row &r, bool color) { char b[300]; bool up = r.m > r.se, dn = -r.m > r.se; snprintf(b, sizeof b, "%s  %-74.74s %+6.2f  +/- %4.2f  %9.0f  %s%s\n", color && up ? "\x1b[32m" : color && dn ? "\x1b[31m" : "", r.name.c_str(), r.m, r.se, r.n, FOCUS.count(r.name) ? "playing" : STOPPED.count(r.name) ? (dn ? "worse, stopped" : "no gain, stopped") : up ? "better" : dn ? "worse" : "too close", color && (up || dn) ? "\x1b[0m" : ""); return b; }
static void judge() { for (auto &r : table()) if (out_(r) && !FOCUS.count(r.name) && !ASKED.count(r.name)) STOPPED.insert(r.name); }
static void show(const str &top) {
  auto R = table(); double o = 0, w = 0; for (auto &d : OWN) { o += SHARE[d.first] * d.second.first / d.second.second; w += SHARE[d.first]; } char h[400]; str s = top; snprintf(h, sizeof h, "  Your list wins %.1f%% of %s against the field.\n\n  %-74s %6s  %8s  %9s\n", w ? 100 * o / w : 0, MODE == "sb=1" ? "games 2 and 3" : "game 1s", "Change to your list", "points", "margin", "games"); s += h; str all = s;
  for (size_t i = 0; i < R.size(); i++) { all += row(R[i], false); if (i < 16 || i + 6 >= R.size()) s += row(R[i], COLOR); else if (i == 16) s += "  ... " + std::to_string(R.size() - 22) + " more in standings.txt ...\n"; }
  if (COLOR) printf("\x1b[H\x1b[J%s", s.c_str()); fflush(stdout); std::ofstream("standings.txt") << all; }

/* ---- what to play next, and the page */
struct Job { str text; int id; double games; };
static std::vector<Job> JOBS; static std::vector<char> TAKEN; static std::vector<str> NAME; static std::map<str, int> IDS, WHERE; static std::map<int, std::pair<str, str>> LIST; static std::map<int, std::vector<int>> MINE; static std::map<int, double> GIVEN; static std::set<str> DONE; static std::set<long> SEEDS;
static std::mutex MU; static double PLAYED = 0, RATE = 0; static bool IDLE = false, SIMILAR = false; static int TOPN = 0; static str FOCUSED;
static int name_id(const str &arm, const str &o) { str n = title(arm, o); auto f = IDS.find(n); if (f != IDS.end()) return f->second; int id = NAME.size(); IDS[n] = id; NAME.push_back(n); LIST[id] = {arm, o}; return id; }
static int add_job(const str &l) {      /* where it is in JOBS, or -1 if it's been played */
  auto j = split(l, '|'); if (j.size() != 5) return -1; double n = atof(j[3].c_str()); SEEDS.insert(atol(j[4].c_str())); if (SHARE[j[0]] < n) SHARE[j[0]] = n; int id = name_id(j[1], j[2]);
  auto f = WHERE.find(l); if (f != WHERE.end()) return f->second; if (DONE.count(l)) { WHERE[l] = -1; GIVEN[id] += 2 * n; return -1; } JOBS.push_back({l, id, 2 * n}); TAKEN.push_back(0); MINE[id].push_back(JOBS.size() - 1); return WHERE[l] = JOBS.size() - 1; }
static bool live(int id) { const str &n = NAME[id]; if (!FOCUS.empty()) return FOCUS.count(n) > 0; return !STOPPED.count(n); }
static double left_() { double g = 0; for (size_t i = 0; i < JOBS.size(); i++) if (!TAKEN[i] && live(JOBS[i].id)) g += JOBS[i].games; return g; }
static int take_(int i) { TAKEN[i] = 1; GIVEN[JOBS[i].id] += JOBS[i].games; return i; }
static str job_text(const str &deck, int id, long seed) { char b[400]; snprintf(b, sizeof b, "%s|%s|%s|%.0f|%ld", deck.c_str(), LIST[id].first.c_str(), LIST[id].second.c_str(), SHARE[deck], seed); return b; }

/* ---- lists like the ones you picked: one card swapped, chosen by what every result so far says each card is worth */
static const struct { const char *code; int main, most; } CARDS[] = {{"DRS", 4, 4}, {"Oracle", 2, 3}, {"DT", 1, 1}, {"DD", 4, 4}, {"Ponder", 4, 4}, {"Cruise", 0, 3}, {"Unearth", 1, 3}, {"BS", 4, 4}, {"Consider", 1, 4}, {"Ritual", 4, 4}, {"Daze", 3, 4}, {"FoW", 4, 4}, {"Myst", 4, 4}, {"Scour", 1, 4}, {"Mox", 2, 4}, {"TS", 0, 4}, {"Vamp", 0, 1}, {"Narco", 0, 2}, {"IoK", 0, 4}, {"Duress", 0, 4}, {"Push", 0, 4}, {"Pierce", 0, 4}, {"Lorien", 0, 4}, {"Dig", 0, 2},
  {"Pool", 1, 4}, {"Cavern", 1, 4}, {"Slick", 4, 4}, {"Strand", 0, 4}, {"Delta", 4, 4}, {"Tarn", 0, 4}, {"Swamp", 1, 2}, {"Sewers", 1, 4}, {"Grave", 4, 4}, {"Tomb", 1, 4}, {"Cata", 4, 4}, {"Island", 0, 2},
  {"Riddler", 0, 0}, {"Frog", 0, 0}, {"Saga", 0, 0}, {"Bauble", 0, 0}, {"Carpet", 0, 0}, {"Veil", 0, 0}, {"River", 0, 0}};      /* most: how many the search for similar lists may use. These last ones only by hand */
static const int NC = sizeof CARDS / sizeof *CARDS; using Vec = std::vector<int>;
static bool delta(const str &arm, Vec &d) { d.assign(NC, 0); auto p = split(arm, '/'); if (p[0] != "none") return false; for (size_t i = 1; i < p.size(); i++) { size_t k = p[i].find_first_of("+-"); if (k == str::npos) return false; str c = p[i].substr(0, k); int at = -1; for (int x = 0; x < NC; x++) if (c == CARDS[x].code) at = x; if (at < 0) return false; d[at] += atoi(p[i].c_str() + k); } return true; }
static str arm_of(Vec d) { auto at = [](const char *c) { for (int i = 0; i < NC; i++) if (!strcmp(CARDS[i].code, c)) return i; return 0; }; int P = at("Pool"), T = at("Tomb"), S = at("Strand"), R = at("Tarn"), C = at("Cata"); str tail;
  if (d[P] <= -1 && d[T] >= 1 && d[S] <= -2 && d[R] <= -2 && d[C] >= 4) d[P]++, d[T]--, d[S] += 2, d[R] += 2, d[C] -= 4, tail = "/Pool-1/Tomb+1/Strand-2/Tarn-2/Cata+4"; str s = "none"; for (int g = 0; g < 2; g++) for (int i = 0; i < NC; i++) if (g ? d[i] > 0 : d[i] < 0) s += str("/") + CARDS[i].code + (d[i] > 0 ? "+" : "") + std::to_string(d[i]); return s + tail; }
static void similar(size_t want) {
  /* a straight-line fit: each card's worth per copy, with how unsure we are of it */
  std::vector<std::vector<double>> A(NC, std::vector<double>(2 * NC, 0)); std::vector<double> y(NC, 0), w(NC, 0); for (int i = 0; i < NC; i++) A[i][i] = 1, A[i][NC + i] = 1;
  auto R = table(); std::map<str, Row> by; for (auto &r : R) by[r.name] = r; std::set<std::pair<Vec, str>> seen; Vec d; for (size_t i = 0; i < NAME.size(); i++) if (delta(LIST[i].first, d)) seen.insert({d, opts(LIST[i].second)});
  for (auto &r : R) { auto f = IDS.find(r.name); if (f == IDS.end() || !opts(LIST[f->second].second).empty() || !delta(LIST[f->second].first, d) || r.n < AWAKE * 0.9) continue; double v = r.se / 1.96, k = 1 / (v * v + 0.09); for (int a = 0; a < NC; a++) if (d[a]) { y[a] += k * d[a] * r.m; for (int b = 0; b < NC; b++) A[a][b] += k * d[a] * d[b]; } }
  for (int i = 0; i < NC; i++) { double p = A[i][i]; for (int c = 0; c < 2 * NC; c++) A[i][c] /= p; for (int q = 0; q < NC; q++) if (q != i && A[q][i] != 0) { double f = A[q][i]; for (int c = 0; c < 2 * NC; c++) A[q][c] -= f * A[i][c]; } }
  for (int i = 0; i < NC; i++) for (int j = 0; j < NC; j++) w[i] += A[i][NC + j] * y[j];
  /* around the best three being played */
  std::vector<std::pair<double, str>> top; for (auto &n : FOCUS) { auto f = by.find(n); if (f == by.end() ? ASKED.count(n) > 0 : f->second.n >= AWAKE * 0.9) top.push_back({f == by.end() ? -9 : f->second.m - 0.5 * f->second.se, n}); } if (top.empty()) return; std::sort(top.rbegin(), top.rend()); if (top.size() > 3) top.resize(3);
  struct New { double v; Vec d; str o; int out, in; }; std::vector<New> z; for (auto &c : top) { int id = IDS[c.second]; if (!delta(LIST[id].first, d)) continue; str o = opts(LIST[id].second); double m = by.count(c.second) ? by[c.second].m : 0;
    for (int a = 0; a < NC; a++) if (CARDS[a].main + d[a] > 0) for (int b = 0; b < NC; b++) if (b != a && CARDS[b].main + d[b] < CARDS[b].most) { Vec e = d; e[a]--; e[b]++; if (seen.count({e, o})) continue; int green = 0; for (int i = 0; i < NC; i++) if (!strcmp(CARDS[i].code, "Pool") || !strcmp(CARDS[i].code, "Tomb")) green += CARDS[i].main + e[i]; if (!green) continue;      /* Carpet needs one after sideboarding */
        double sd = std::sqrt(std::max(0.0, A[a][NC + a] + A[b][NC + b] - 2 * A[a][NC + b])); z.push_back({m + w[b] - w[a] + 0.6 * sd, e, o, a, b}); } }
  std::sort(z.begin(), z.end(), [](const New &a, const New &b) { return a.v > b.v; }); std::map<int, int> out, in; for (auto &n : z) { if (!want) break; if (seen.count({n.d, n.o}) || out[n.out] > 3 || in[n.in] > 3) continue; out[n.out]++; in[n.in]++; seen.insert({n.d, n.o}); want--; FOCUS.insert(NAME[name_id(arm_of(n.d), n.o.empty() ? MODE : MODE + " " + n.o)]); } }
/* Drop the ones that are clearly behind the leader, and try new ones in their place */
static void climb() {
  if (TOPN) { auto R = table(); std::set<str> f; for (auto &r : R) if ((int)f.size() < TOPN && r.n >= AWAKE / 4 && IDS.count(r.name)) f.insert(r.name), STOPPED.erase(r.name); if (f.size()) FOCUS = f; return; }      /* whichever lists are ahead right now */
  if (!SIMILAR || FOCUS.empty() || AWAKE <= 0) return; auto R = table(); std::map<str, Row> by; const Row *lead = nullptr; for (auto &r : R) { by[r.name] = r; if (FOCUS.count(r.name) && r.n >= AWAKE * 0.9 && (!lead || r.m - 0.5 * r.se > lead->m - 0.5 * lead->se)) lead = &r; }
  if (lead) for (auto it = FOCUS.begin(); it != FOCUS.end();) { auto f = by.find(*it); if (f != by.end() && !ASKED.count(*it) && f->second.n >= AWAKE * 0.9 && f->second.m + f->second.se < lead->m) { STOPPED.insert(*it); it = FOCUS.erase(it); } else ++it; }
  size_t fresh = 0; for (auto &n : FOCUS) { auto f = by.find(n); fresh += f == by.end() || f->second.n < 3 * AWAKE; } if (FOCUS.size() < 20 && fresh < 8) similar(std::min<size_t>(12, 20 - FOCUS.size())); }

/* Lists you typed in. They're kept in added.txt, and go first until they've caught up */
static std::set<int> ADDED;
static str add_list(const str &text) {
  Vec d; if (!delta("none/" + text, d)) return "I don't know one of those cards."; int sum = 0; bool any = false, rid = false; for (int i = 0; i < NC; i++) { int n = CARDS[i].main + d[i]; sum += d[i]; any |= d[i] != 0; str c = CARDS[i].code; if (c == "Riddler") rid = n > 0; if (n < 0) return "That cuts more " + c + " than you play."; if (n > (c == "DT" || c == "Vamp" ? 1 : c == "Swamp" || c == "Island" ? 20 : 4)) return "That's too many " + c + "."; }
  if (!any) return "That's the same as your list."; if (sum) return "That makes " + std::to_string(60 + sum) + " cards, not 60."; str o = rid ? MODE + " lurrus=0" : MODE; int id = -1; for (size_t i = 0; i < NAME.size(); i++) { Vec e; if (delta(LIST[i].first, e) && e == d && opts(LIST[i].second) == opts(o)) id = i; }
  bool had = id >= 0; if (!had) id = name_id(arm_of(d), o); ADDED.insert(id); ASKED.insert(NAME[id]); STOPPED.erase(NAME[id]); if (!FOCUS.empty() && !TOPN) FOCUS.insert(NAME[id]); auto s = SEEDS; for (long x : s) for (auto &k : SHARE) add_job(job_text(k.first, id, x)); return (had ? "Already there, so it goes first now: " : "Added: ") + NAME[id]; }

static int pick() {      /* the next job. Your own list is always played, since the others are measured against it */
  static size_t low = 0; int base = name_id("none", MODE);
  { int id = -1; for (int k : ADDED) if (GIVEN[k] < 5 * AWAKE && !STOPPED.count(NAME[k]) && (id < 0 || GIVEN[k] < GIVEN[id])) { bool any = false; for (int i : MINE[k]) any |= !TAKEN[i]; if (any) id = k; } if (id >= 0) for (int i : MINE[id]) if (!TAKEN[i]) { auto j = split(JOBS[i].text, '|'); int b = add_job(job_text(j[0], base, atol(j[4].c_str()))); return take_(b >= 0 && !TAKEN[b] ? b : i); } }
  if (FOCUS.empty()) { while (low < JOBS.size() && TAKEN[low]) low++; int last = -1; for (size_t i = JOBS.size(); i-- > low;) if (!TAKEN[i] && JOBS[i].id != base && live(JOBS[i].id)) { last = i; break; }
    for (int i = low; i <= last; i++) if (!TAKEN[i] && (JOBS[i].id == base || live(JOBS[i].id))) return take_(i); return -1; }
  /* your picks: whichever has played the fewest games, and first your own list's games on the same shuffles */
  int id = -1; for (auto &n : FOCUS) { int k = IDS[n]; if (id < 0 || GIVEN[k] < GIVEN[id]) id = k; } if (id < 0) return -1;
  for (int go = 0; go < 2; go++) { for (int i : MINE[id]) if (!TAKEN[i]) { auto j = split(JOBS[i].text, '|'); int b = add_job(job_text(j[0], base, atol(j[4].c_str()))); return take_(b >= 0 && !TAKEN[b] ? b : i); }
    std::set<long> s = SEEDS; s.insert(SEEDS.empty() ? 1 : *SEEDS.rbegin() + 1); for (long x : s) { bool any = false; for (auto &d : SHARE) { size_t n = JOBS.size(); add_job(job_text(d.first, id, x)); any |= JOBS.size() > n; } if (any) break; } }
  return -1; }
static void set_focus(const std::set<str> &f) { FOCUS.clear(); ASKED.clear(); for (auto &n : f) if (IDS.count(n) && n != "your list") { FOCUS.insert(n); ASKED.insert(n); STOPPED.erase(n); } }
static void save_focus() { FOCUSED = TOPN ? "#top " + std::to_string(TOPN) + "\n" : SIMILAR ? "#similar\n" : ""; if (!TOPN) for (auto &n : ASKED) if (FOCUS.count(n)) FOCUSED += n + "\n"; std::ofstream("focus.txt", std::ios::binary) << FOCUSED; }
static void read_focus() { std::ifstream f("focus.txt", std::ios::binary); if (!f) return; str s((std::istreambuf_iterator<char>(f)), {}); if (s == FOCUSED) return; FOCUSED = s; std::set<str> w; SIMILAR = false; TOPN = 0; for (auto &l : split(s, '\n')) if (clean(l) == "#similar") SIMILAR = true; else if (!l.compare(0, 5, "#top ")) TOPN = std::max(1, atoi(l.c_str() + 5)); else if (!clean(l).empty()) w.insert(clean(l)); set_focus(w); if (TOPN) climb(); }
static str data_() {
  auto R = table(); double o = 0, w = 0; for (auto &d : OWN) { o += SHARE[d.first] * d.second.first / d.second.second; w += SHARE[d.first]; } char b[500]; snprintf(b, sizeof b, "{\"list\":%.2f,\"games\":%.0f,\"rate\":%.0f,\"left\":%.0f,\"idle\":%s,\"focus\":%d,\"sb\":%s,\"similar\":%s,\"top\":%d,\"rows\":[", w ? 100 * o / w : 0, PLAYED, RATE, RATE > 0 ? left_() / RATE / 60 : 0, IDLE ? "true" : "false", (int)FOCUS.size(), MODE == "sb=1" ? "true" : "false", SIMILAR ? "true" : "false", TOPN); str s = b;
  for (size_t i = 0; i < R.size(); i++) { snprintf(b, sizeof b, "%s{\"n\":\"%s\",\"m\":%.3f,\"s\":%.3f,\"g\":%.0f,\"st\":\"%s\"}", i ? "," : "", R[i].name.c_str(), R[i].m, R[i].se, R[i].n, FOCUS.count(R[i].name) ? "focus" : STOPPED.count(R[i].name) ? "stopped" : ""); s += b; } return s + "]}"; }
/* Only this computer can reach it, and only the page itself can give it orders: another site can't send the X-Sim header or use our name. */
static void answer(SOCKET c, int port) {
  str q; char b[8192]; size_t body = str::npos, want = 0; while (q.size() < 200000) { int n = recv(c, b, sizeof b, 0); if (n <= 0) break; q.append(b, n); if (body == str::npos && (body = q.find("\r\n\r\n")) != str::npos) { body += 4; str h = q.substr(0, body); for (char &x : h) x = tolower(x); size_t k = h.find("content-length:"); want = k == str::npos ? 0 : atol(h.c_str() + k + 15); } if (body != str::npos && q.size() >= body + want) break; }
  if (body == str::npos) return; str h = q.substr(0, body), low = h; for (char &x : low) x = tolower(x); str p = std::to_string(port); bool ours = low.find("host: localhost:" + p + "\r") != str::npos || low.find("host: 127.0.0.1:" + p + "\r") != str::npos; str type = "text/html; charset=utf-8", out; int code = 200;
  if (!ours) code = 403; else if (!h.compare(0, 6, "GET / ")) out = PAGE; else if (!h.compare(0, 10, "GET /data ")) { std::lock_guard<std::mutex> g(MU); out = data_(); type = "application/json"; }
  else if (!h.compare(0, 11, "GET /cards ")) { out = "{"; for (auto &c : CARDS) out += str(out.size() > 1 ? "," : "") + "\"" + c.code + "\":" + std::to_string(c.main); out += "}"; type = "application/json"; }
  else if (!h.compare(0, 10, "POST /add ") && low.find("\r\nx-sim: 1\r") != str::npos) { std::lock_guard<std::mutex> g(MU); str x = clean(q.substr(body)); out = add_list(x); if (!out.compare(0, 5, "Added")) std::ofstream("added.txt", std::ios::app) << x << "\n"; type = "text/plain"; }
  else if (!h.compare(0, 9, "POST /do ") && low.find("\r\nx-sim: 1\r") != str::npos) { auto l = split(q.substr(body), '\n'); std::set<str> n; for (size_t i = 1; i < l.size(); i++) n.insert(clean(l[i])); std::lock_guard<std::mutex> g(MU);
    if ((l[0] == "focus" || l[0] == "similar") && n.size()) TOPN = 0, SIMILAR = l[0] == "similar", set_focus(n), climb(); else if (!l[0].compare(0, 4, "top ")) TOPN = std::min(50, std::max(1, atoi(l[0].c_str() + 4))), SIMILAR = false, set_focus({}), climb(); else if (l[0] == "all") FOCUS.clear(), SIMILAR = false, TOPN = 0; else if (l[0] == "stop") for (auto &x : n) { FOCUS.erase(x); ASKED.erase(x); STOPPED.insert(x); } save_focus(); out = "ok"; }
  else code = 404;
  str r = "HTTP/1.1 " + std::to_string(code) + (code == 200 ? " OK" : " No") + "\r\nContent-Type: " + type + "\r\nContent-Length: " + std::to_string(out.size()) + "\r\nCache-Control: no-store\r\nConnection: close\r\n\r\n" + out; size_t k = 0; while (k < r.size()) { int n = send(c, r.data() + k, (int)std::min<size_t>(r.size() - k, 60000), 0); if (n <= 0) break; k += n; } }
static int serve() {      /* the port, or 0 if it couldn't */
#ifdef _WIN32
  WSADATA w; if (WSAStartup(0x202, &w)) return 0;
#endif
  for (int port = 8777; port < 8787; port++) { SOCKET s = socket(AF_INET, SOCK_STREAM, 0); sockaddr_in a{}; a.sin_family = AF_INET; a.sin_port = htons(port); a.sin_addr.s_addr = htonl(INADDR_LOOPBACK); if (bind(s, (sockaddr *)&a, sizeof a) || listen(s, 16)) { closesocket(s); continue; }
    std::thread([s, port] { for (;;) { SOCKET c = accept(s, 0, 0); if ((long long)c < 0) continue;
#ifdef _WIN32
          DWORD ms = 5000;
#else
          timeval ms{5, 0};
#endif
          setsockopt(c, SOL_SOCKET, SO_RCVTIMEO, (const char *)&ms, sizeof ms); answer(c, port); closesocket(c); } }).detach(); return port; }
  return 0; }
int main(int argc, char **argv) {
#ifdef _WIN32
  char me[MAX_PATH]; GetModuleFileNameA(0, me, MAX_PATH); str dir = me; SetCurrentDirectoryA(dir.substr(0, dir.find_last_of('\\')).c_str());
  _putenv("PLAYBOOK=playbook.txt"); SetPriorityClass(GetCurrentProcess(), BELOW_NORMAL_PRIORITY_CLASS); full_speed(); SetThreadExecutionState(ES_CONTINUOUS | ES_SYSTEM_REQUIRED);
  DWORD mode = 0; HANDLE con = GetStdHandle(STD_OUTPUT_HANDLE); COLOR = GetConsoleMode(con, &mode) && SetConsoleMode(con, mode | 4);      /* 4: colors and moving the cursor */
#else
  COLOR = isatty(1); setenv("PLAYBOOK", "playbook.txt", 1);
#endif
  int cores = std::thread::hardware_concurrency(), at_once = argc > 1 ? atoi(argv[1]) : 0; if (at_once < 1) at_once = std::max(1, cores - 2);
  str jf = argc > 2 ? argv[2] : "jobs.txt", rf = argc > 3 ? argv[3] : "results.txt", l;
  std::vector<str> had; { std::ifstream f(rf); while (std::getline(f, l)) { auto t = l.find('\t'); if (t != str::npos && l.compare(t + 1, 4, "FAIL")) DONE.insert(l.substr(0, t)), score(l), had.push_back(l.substr(0, t)); } }
  if (argc > 4) { std::ifstream f(argv[4]); while (std::getline(f, l)) { auto j = split(l.substr(0, l.find('\t')), '|'); if (j.size() == 5 && !DONE.count(l.substr(0, l.find('\t')))) score(l), name_id(j[1], j[2]); } }      /* an earlier run with the same duel, to learn from */
  { std::ifstream f(jf); while (std::getline(f, l)) { l = clean(l); if (l.empty()) continue; auto j = split(l, '|'); if (j.size() == 5) { auto o = split(j[2], ' '); if (o[0] == "sb=1") MODE = o[0]; } add_job(l); } } for (auto &x : had) add_job(x);
  for (auto &d : SHARE) AWAKE += 2 * d.second; { std::ifstream f("added.txt"); while (std::getline(f, l)) if (!clean(l).empty()) add_list(clean(l)); } judge(); read_focus();
  printf("%d threads on this computer, using %d. %zu jobs to play, %zu already done.\n", cores, at_once, JOBS.size(), DONE.size()); fflush(stdout);
  std::ofstream out(rf, std::ios::app); int bad = 0; auto t0 = std::chrono::steady_clock::now(); auto now = [&] { return std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count(); }; std::vector<std::thread> th; str oops; bool quit = false, stay = !getenv("RUN_EXIT"); std::vector<std::pair<double, double>> past;
  int port = serve(); char url[60]; snprintf(url, sizeof url, "http://localhost:%d", port);
#ifdef _WIN32
  if (port) ShellExecuteA(0, "open", url, 0, 0, SW_SHOWNORMAL);
#endif
  for (int i = 0; i < at_once; i++) th.emplace_back([&, i] { int n = 0; for (;;) { int k; str job; { std::lock_guard<std::mutex> g(MU); if (quit) return; k = pick(); if (k >= 0) { job = JOBS[k].text; IDLE = false; } }
      if (k < 0) { if (!stay || !port) return; if (!i) IDLE = true; std::this_thread::sleep_for(std::chrono::seconds(1)); continue; }
      str r = job + '\t' + play(job); std::lock_guard<std::mutex> g(MU); out << r << '\n' << std::flush; score(r); DONE.insert(job); if (++n % 3 == 0) judge(), climb(); if (r.find("\tFAIL") != str::npos && bad++ < 3) oops += "  " + r + "\n"; PLAYED += JOBS[k].games; } });
  auto tell = [&] { std::lock_guard<std::mutex> g(MU); read_focus(); if (PLAYED > 0 && now() > 8) past.push_back({now(), PLAYED}); if (past.size() > 13) past.erase(past.begin()); double dt = past.size() ? past.back().first - past[0].first : 0; RATE = dt > 0 ? (PLAYED - past[0].second) / dt : 0; char h[600], w[200]; double m = RATE > 0 ? left_() / RATE / 60 : 0;
    if (IDLE) snprintf(w, sizeof w, "everything is played"); else if (TOPN) snprintf(w, sizeof w, "always playing the top %d", TOPN); else if (SIMILAR) snprintf(w, sizeof w, "trying similar lists, %d in play", (int)FOCUS.size()); else if (FOCUS.size()) snprintf(w, sizeof w, "playing only %d change%s", (int)FOCUS.size(), FOCUS.size() > 1 ? "s" : ""); else snprintf(w, sizeof w, "at most %.0f min left", m);
    snprintf(h, sizeof h, "\n  DOOMSDAY SIMULATOR   %.0f games this run   %.0f a second   %s\n  Pick what to play at %s\n", PLAYED, RATE, w, port ? url : "(the page couldn't start)"); show(h + oops); };
  std::thread clock_([&] { for (int s = 0;; s++) { std::this_thread::sleep_for(std::chrono::seconds(1)); { std::lock_guard<std::mutex> g(MU); if (quit) return; } if (s % 5 == 1) tell(); } });
  for (auto &t : th) t.join(); { std::lock_guard<std::mutex> g(MU); quit = true; } clock_.join(); tell(); printf("\nFinished. %d failed. The answers are in %s.\n", bad, rf.c_str()); return bad > 0; }
