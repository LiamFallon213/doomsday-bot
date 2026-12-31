/* Plays every line of jobs.txt with duel, several at a time, and adds each answer to results.txt.
 * Stop it whenever you like: next time it carries on with the lines that aren't in results.txt yet.
 *   run [how many at once] [jobs file] [results file]        a job is  deck|list|options|games|seed */
#include <algorithm>
#include <atomic>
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
#include <windows.h>
#define popen _popen
#define pclose _pclose
static const char *DUEL = "duel.exe";
#else
#include <unistd.h>
static const char *DUEL = "./duel";
#endif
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
static const char *NAMES[][2] = {{"DRS", "Deathrite"}, {"DT", "Demonic Tutor"}, {"DD", "Doomsday"}, {"Cruise", "Cruise"}, {"BS", "Brainstorm"}, {"Ritual", "Dark Ritual"}, {"FoW", "Force"}, {"Myst", "Mystical"}, {"Scour", "Scour"}, {"Mox", "Chrome Mox"}, {"TS", "Thoughtseize"}, {"Veil", "Veil of Summer"}, {"Bauble", "Vexing Bauble"}, {"Vamp", "Vampiric Tutor"}, {"Narco", "Narcomoeba"}, {"IoK", "Inquisition"}, {"Push", "Push"}, {"Pierce", "Spell Pierce"}, {"Lorien", "Lorien Revealed"}, {"Dig", "Dig Through Time"}, {"Blank", "blank card"}, {"Riddler", "Riddler"}, {"Pool", "Breeding Pool"}, {"Cavern", "Cavern"}, {"Slick", "Darkslick"}, {"Strand", "Flooded Strand"}, {"Delta", "Polluted Delta"}, {"Tarn", "Scalding Tarn"}, {"Sewers", "Sewers"}, {"Grave", "Watery Grave"}, {"River", "Underground River"}, {"Tomb", "Overgrown Tomb"}, {"Cata", "Verdant Catacombs"}};
static str opts(const str &o) { str r; for (auto &w : split(o, ' ')) if (!w.empty() && w != "game1=1") r += (r.empty() ? "" : " ") + w; return r; }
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
static bool COLOR = false;
static str row(const Row &r, bool color) { char b[300]; bool up = r.m > r.se, dn = -r.m > r.se; snprintf(b, sizeof b, "%s  %-74.74s %+6.2f  +/- %4.2f  %9.0f  %s%s\n", color && up ? "\x1b[32m" : color && dn ? "\x1b[31m" : "", r.name.c_str(), r.m, r.se, r.n, STOPPED.count(r.name) ? (dn ? "worse, stopped" : "no gain, stopped") : up ? "better" : dn ? "worse" : "too close", color && (up || dn) ? "\x1b[0m" : ""); return b; }
static void judge() { for (auto &r : table()) if (out_(r)) STOPPED.insert(r.name); }
static void show(const str &top) {
  auto R = table(); double o = 0, w = 0; for (auto &d : OWN) { o += SHARE[d.first] * d.second.first / d.second.second; w += SHARE[d.first]; } char h[400]; str s = top; snprintf(h, sizeof h, "  Your list wins %.1f%% of game 1s against the field.\n\n  %-74s %6s  %8s  %9s\n", w ? 100 * o / w : 0, "Change to your list", "points", "margin", "games"); s += h; str all = s;
  for (size_t i = 0; i < R.size(); i++) { all += row(R[i], false); if (i < 16 || i + 6 >= R.size()) s += row(R[i], COLOR); else if (i == 16) s += "  ... " + std::to_string(R.size() - 22) + " more in standings.txt ...\n"; }
  if (COLOR) printf("\x1b[H\x1b[J%s", s.c_str()); fflush(stdout); std::ofstream("standings.txt") << all; }
int main(int argc, char **argv) {
#ifdef _WIN32
  char me[MAX_PATH]; GetModuleFileNameA(0, me, MAX_PATH); str dir = me; SetCurrentDirectoryA(dir.substr(0, dir.find_last_of('\\')).c_str());
  _putenv("PLAYBOOK=playbook.txt"); SetPriorityClass(GetCurrentProcess(), BELOW_NORMAL_PRIORITY_CLASS); SetThreadExecutionState(ES_CONTINUOUS | ES_SYSTEM_REQUIRED);
  DWORD mode = 0; HANDLE con = GetStdHandle(STD_OUTPUT_HANDLE); COLOR = GetConsoleMode(con, &mode) && SetConsoleMode(con, mode | 4);      /* 4: colors and moving the cursor */
#else
  COLOR = isatty(1); setenv("PLAYBOOK", "playbook.txt", 1);
#endif
  int cores = std::thread::hardware_concurrency(), at_once = argc > 1 ? atoi(argv[1]) : 0; if (at_once < 1) at_once = std::max(1, cores - 2);
  str jf = argc > 2 ? argv[2] : "jobs.txt", rf = argc > 3 ? argv[3] : "results.txt", l;
  std::set<str> done; { std::ifstream f(rf); while (std::getline(f, l)) { auto t = l.find('\t'); if (t != str::npos && l.compare(t + 1, 4, "FAIL")) done.insert(l.substr(0, t)), score(l); } }
  std::vector<str> jobs; double all = 0; { std::ifstream f(jf); while (std::getline(f, l)) { l = clean(l); if (l.empty() || done.count(l)) continue; auto j = split(l, '|'); if (j.size() == 5) { jobs.push_back(l); all += 2 * atof(j[3].c_str()); SHARE[j[0]] = std::max(SHARE[j[0]], atof(j[3].c_str())); } } }
  printf("%d threads on this computer, using %d. %zu jobs to play (%.0f games), %zu already done.\n", cores, at_once, jobs.size(), all, done.size()); fflush(stdout);
  for (auto &d : SHARE) AWAKE += 2 * d.second; judge();
  if (jobs.empty()) { show("  Everything is played.\n"); return 0; }
  std::ofstream out(rf, std::ios::app); std::mutex mu; std::atomic<size_t> next{0}; double played = 0; int bad = 0; auto t0 = std::chrono::steady_clock::now(); double last = 0; std::vector<std::thread> th; str oops;
  for (int i = 0; i < at_once; i++) th.emplace_back([&] { for (size_t k; (k = next++) < jobs.size();) { { auto j = split(jobs[k], '|'); std::lock_guard<std::mutex> g(mu); if (STOPPED.count(title(j[1], j[2]))) { all -= 2 * atof(j[3].c_str()); continue; } } str r = jobs[k] + '\t' + play(jobs[k]); std::lock_guard<std::mutex> g(mu); out << r << '\n' << std::flush; score(r); if (k % 40 == 0) judge();
      if (r.find("\tFAIL") != str::npos && bad++ < 3) oops += "  " + r + "\n"; played += 2 * atof(split(jobs[k], '|')[3].c_str());
      double s = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count(); if (s - last > 5 || played >= all) { last = s; double v = played / s, left = (all - played) / v / 60; char h[400];
        snprintf(h, sizeof h, "\n  DOOMSDAY SIMULATOR   %.1f%% done   %.0f games this run   %.0f a second   at most %.0f min left\n", 100 * played / all, played, v, left); show(h + oops); if (!COLOR) printf("%s", h), fflush(stdout); } } });
  for (auto &t : th) t.join(); printf("\nFinished. %d failed. The answers are in %s.\n", bad, rf.c_str()); return bad > 0; }
