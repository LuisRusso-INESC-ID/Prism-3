/* Upper bounds for Rubik(Prism_3) in FTM, one coset of
 * H = <T, B, S_i^2> at a time.  Compiled with -DQTM it works in
 * QTM, where S_i^2 costs 2 and the searches are weighted.
 *
 * For a right coset c = H r, every word for x = h r can be
 * written p h' with H p = c.  Taking the phase-1 words p of length
 * at most d1(c) + SLACK, the distance of x is at most
 * min_p |p| + |h r p^-1|_H, and a multi-source breadth-first
 * search in H computes the largest such bound over the coset.
 *
 * Usage: coset DEPTH SLACK WORKER WORKERS
 *   bounds every coset at phase-1 distance DEPTH (DEPTH 0 is H
 *   itself) and prints a histogram of the bounds. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define NM 13
#define NH 7
#define CO 243
#define NE 19683
#define NCOSET (CO * 2 * NE)
#define HSIZE (720 * 720 * 48)
#define HORDER 3110400

static int32_t *cp, *co, *ep, *eo;
static int32_t *pco, *ppar, *pec, *hcp, *htb, *hvt;
static int8_t *d1;
static int face[NM], inv[NM], start, cost[NM], hcost[NH];
static int fact[10] = {1, 1, 2, 6, 24, 120, 720, 5040, 40320,
                       362880};

typedef struct {
    int cp, co, ep, eo;
} state;

static void *load(const char *name, size_t n)
{
    char file[64];
    snprintf(file, sizeof file, "tables/%s.bin", name);
    FILE *f = fopen(file, "rb");
    void *buf = malloc(n);
    if (!f || fread(buf, 1, n, f) != n) {
        fprintf(stderr, "cannot read %s\n", file);
        exit(1);
    }
    fclose(f);
    return buf;
}

static void setup(void)
{
    cp = load("cp_h", 720 * NM * 4);
    co = load("co_h", CO * NM * 4);
    ep = load("ep_h", 362880L * NM * 4);
    eo = load("eo_h", 256 * NM * 4);
    pco = load("pco", CO * NM * 4);
    ppar = load("ppar", NM * 4);
    pec = load("pec", (size_t)NE * NM * 4);
    hcp = load("hcp", 720 * NH * 4);
    htb = load("htb", 720 * NH * 4);
    hvt = load("hvt", 48 * NH * 4);
    d1 = load("pd1", NCOSET);
    FILE *f = fopen("tables/pstart.txt", "r");
    if (!f || fscanf(f, "%d", &start) != 1)
        exit(1);
    fclose(f);
    /* moves: T T2 B B2 S0 S0^2 S0^3 S1 ... S2^3 */
    int fc[NM] = {0, 0, 1, 1, 2, 2, 2, 3, 3, 3, 4, 4, 4};
    int iv[NM] = {1, 0, 3, 2, 6, 5, 4, 9, 8, 7, 12, 11, 10};
    memcpy(face, fc, sizeof fc);
    memcpy(inv, iv, sizeof iv);
    for (int m = 0; m < NM; m++)
        cost[m] = 1;
    for (int j = 0; j < NH; j++)
        hcost[j] = 1;
#ifdef QTM
    cost[5] = cost[8] = cost[11] = 2;
    hcost[4] = hcost[5] = hcost[6] = 2;
#endif
}

static state apply(state s, int m)
{
    state t = {cp[s.cp * NM + m], co[s.co * NM + m],
               ep[(long)s.ep * NM + m], eo[s.eo * NM + m]};
    return t;
}

static int cmove(int c, int m)
{
    int e = c % NE, rest = c / NE;
    int p = rest % 2, k = rest / 2;
    return (pco[k * NM + m] * 2 + (p ^ ppar[m])) * NE
           + pec[e * NM + m];
}

/* Phase-1 distances with the move costs, by Dial's algorithm. */
static void weighted_d1(void)
{
    int8_t *d = malloc(NCOSET);
    memset(d, -1, NCOSET);
    int *b[3], nb[3] = {0, 0, 0};
    for (int i = 0; i < 3; i++)
        b[i] = malloc(NCOSET / 2 * sizeof(int));
    d[start] = 0;
    b[0][nb[0]++] = start;
    for (int level = 0; nb[0] + nb[1] + nb[2] > 0; level++) {
        int k = level % 3, n = nb[k];
        nb[k] = 0;
        for (int i = 0; i < n; i++) {
            int c = b[k][i];
            if (d[c] != level)
                continue;
            for (int m = 0; m < NM; m++) {
                int c2 = cmove(c, m), l2 = level + cost[m];
                if (d[c2] >= 0 && d[c2] <= l2)
                    continue;
                d[c2] = l2;
                b[l2 % 3][nb[l2 % 3]++] = c2;
            }
        }
    }
    for (int i = 0; i < 3; i++)
        free(b[i]);
#ifndef QTM
    if (memcmp(d, d1, NCOSET)) {
        fprintf(stderr, "phase-1 table differs\n");
        exit(1);
    }
#endif
    free(d1);
    d1 = d;
}

static void unrank(int r, int n, int *out)
{
    int items[10];
    for (int i = 0; i < n; i++)
        items[i] = i;
    for (int i = 0; i < n; i++) {
        int f = fact[n - 1 - i], k = r / f;
        r %= f;
        out[i] = items[k];
        for (int j = k; j < n - 1 - i; j++)
            items[j] = items[j + 1];
    }
}

static int rank(const int *p, int n)
{
    int r = 0;
    for (int i = 0; i < n; i++) {
        int c = 0;
        for (int j = i + 1; j < n; j++)
            c += p[j] < p[i];
        r += c * fact[n - 1 - i];
    }
    return r;
}

static int hcode(state s)
{
    int e[9], v[3], bits = 0, sum = 0;
    unrank(s.ep, 9, e);
    if (s.co != 0) {
        fprintf(stderr, "not in H\n");
        exit(1);
    }
    for (int i = 0; i < 8; i++) {
        int b = (s.eo >> (7 - i)) & 1;
        sum += b;
        if (i < 6 && b) {
            fprintf(stderr, "not in H\n");
            exit(1);
        }
        if (i >= 6)
            bits |= b << (i - 6);
    }
    bits |= (sum & 1) << 2;
    for (int i = 0; i < 3; i++)
        v[i] = e[6 + i] - 6;
    int tb = rank(e, 6), vt = rank(v, 3) * 8 + bits;
    return (s.cp * 720 + tb) * 48 + vt;
}

/* sources: H codes with the length of their phase-1 word */
static int *src, *srclen, nsrc, capsrc;
static int path[32];

static void add_source(int code, int len)
{
    if (nsrc == capsrc) {
        capsrc = capsrc ? 2 * capsrc : 1024;
        src = realloc(src, capsrc * sizeof *src);
        srclen = realloc(srclen, capsrc * sizeof *srclen);
    }
    src[nsrc] = code;
    srclen[nsrc++] = len;
}

/* g is the cost of the word so far and k its number of moves */
static void dfs2(int c, state s, int g, int budget, int k)
{
    if (c == start) {
        add_source(hcode(s), g);
        if (k > 0)
            return;
    }
    for (int m = 0; m < NM; m++) {
        if (k > 0 && face[m] == face[path[k - 1]])
            continue;
        int c2 = cmove(c, m), g2 = g + cost[m];
        if (d1[c2] > budget - g2)
            continue;
        path[k] = m;
        dfs2(c2, apply(s, m), g2, budget, k + 1);
    }
}

static void dfs(int c, state s, int g, int budget)
{
    dfs2(c, s, g, budget, 0);
}

static int rword[32], rlen;

static state representative(int c)
{
    int q[32], n = 0;
    while (c != start) {
        for (int m = 0; m < NM; m++) {
            int c2 = cmove(c, m);
            if (d1[c2] == d1[c] - cost[m]) {
                q[n++] = m;
                c = c2;
                break;
            }
        }
    }
    state s = {0, 0, 0, 0};
    rlen = 0;
    for (int i = n - 1; i >= 0; i--) {
        rword[rlen++] = inv[q[i]];
        s = apply(s, inv[q[i]]);
    }
    return s;
}

static int32_t *cid, *nbr, *hpar;
static int8_t *hgen;
static uint8_t *hd;
static int *bucket[3];

static int hstep(int x, int j)
{
    int v = x % 48, rest = x / 48;
    int t = rest % 720, a = rest / 720;
    return (hcp[a * NH + j] * 720 + htb[t * NH + j]) * 48
           + hvt[v * NH + j];
}

/* Number the elements of H and tabulate their neighbours. */
static void compact(void)
{
    cid = malloc(HSIZE * sizeof *cid);
    memset(cid, -1, HSIZE * sizeof *cid);
    int *code = malloc(HORDER * sizeof *code);
    hpar = malloc(HORDER * sizeof *hpar);
    hgen = malloc(HORDER);
    int n = 0;
    cid[0] = n;
    hpar[n] = -1;
    code[n++] = 0;
    for (int i = 0; i < n; i++)
        for (int j = 0; j < NH; j++) {
            int y = hstep(code[i], j);
            if (cid[y] < 0) {
                cid[y] = n;
                hpar[n] = i;
                hgen[n] = j;
                code[n++] = y;
            }
        }
    if (n != HORDER) {
        fprintf(stderr, "H has %d elements\n", n);
        exit(1);
    }
    nbr = malloc((size_t)HORDER * NH * sizeof *nbr);
    for (int i = 0; i < n; i++)
        for (int j = 0; j < NH; j++)
            nbr[i * NH + j] = cid[hstep(code[i], j)];
    free(code);
}

static int cmp_len(const void *a, const void *b)
{
    int x = srclen[*(const int *)a], y = srclen[*(const int *)b];
    return x - y;
}

/* Largest multi-source distance over H; -1 if H is not covered. */
static int bound(void)
{
    int *order = malloc(nsrc * sizeof *order);
    for (int i = 0; i < nsrc; i++)
        order[i] = i;
    qsort(order, nsrc, sizeof *order, cmp_len);
    memset(hd, 0xff, HORDER);
    long seen = 0;
    int nb[3] = {0, 0, 0}, k = 0, last = 0;
    for (int level = 0; nb[0] + nb[1] + nb[2] > 0 || k < nsrc;
         level++) {
        int *cur = bucket[level % 3];
        while (k < nsrc && srclen[order[k]] == level) {
            int x = cid[src[order[k++]]];
            if (hd[x] > level) {
                seen += hd[x] == 0xff;
                hd[x] = level;
                cur[nb[level % 3]++] = x;
            }
        }
        int n = nb[level % 3];
        nb[level % 3] = 0;
        for (int i = 0; i < n; i++) {
            int x = cur[i];
            if (hd[x] != level)
                continue;
            last = level;
            const int32_t *ny = nbr + (size_t)x * NH;
            for (int j = 0; j < NH; j++) {
                int y = ny[j], l2 = level + hcost[j];
                if (hd[y] <= l2)
                    continue;
                seen += hd[y] == 0xff;
                hd[y] = l2;
                bucket[l2 % 3][nb[l2 % 3]++] = y;
            }
        }
    }
    free(order);
    return seen == HORDER ? last : -1;
}

/* H generators as moves of the full puzzle, and their inverses */
static const int hmove[NH] = {0, 1, 2, 3, 5, 8, 11};
static const int hinv[NH] = {1, 0, 3, 2, 4, 5, 6};

/* Print the positions h r of the coset whose bound is at least
 * min, where y = h^-1 is a node at such a level, at most cap.
 */
static int dump(int min, FILE *out, int cap)
{
    int printed = 0;
    for (int y = 0; y < HORDER && printed < cap; y++) {
        if (hd[y] == 0xff || hd[y] < min)
            continue;
        /* y = g_1 ... g_k from the identity, so y^-1 is the word
         * g_k^-1 ... g_1^-1, applied before r */
        state s = {0, 0, 0, 0};
        for (int x = y; hpar[x] >= 0; x = hpar[x])
            s = apply(s, hmove[hinv[(int)hgen[x]]]);
        for (int i = 0; i < rlen; i++)
            s = apply(s, rword[i]);
        fprintf(out, "%d %d %d %d\n", s.cp, s.co, s.ep, s.eo);
        printed++;
    }
    return printed;
}

static FILE *hard;
static int hardcap, hardmin;

static void run_one(int c, int slack, long *hist, FILE *out,
                    long weight)
{
    nsrc = 0;
    dfs(c, representative(c), 0, d1[c] + slack);
    int b = bound();
    hist[b < 0 ? 63 : b] += weight;
    long tight = 0;
    for (int y = 0; y < HORDER; y++)
        tight += hd[y] == b;
    if (out) {
        fprintf(out, "%d %d %d %ld\n", c, d1[c], b, tight);
        fflush(out);
    }
    if (hard && b >= hardmin)
        dump(hardmin, hard, hardcap);
}

int main(int argc, char **argv)
{
    if (argc < 5) {
        fprintf(stderr, "usage: coset DEPTH|canon|list SLACK WORKER "
                        "WORKERS [FILE]\n");
        return 1;
    }
    int slack = atoi(argv[2]);
    int worker = atoi(argv[3]), workers = atoi(argv[4]);
    setup();
    compact();
    hd = malloc(HORDER);
    for (int i = 0; i < 3; i++)
        bucket[i] = malloc(HORDER * sizeof(int));
    weighted_d1();
    long hist[64] = {0}, count = 0;
    FILE *out = argc > 5 ? fopen(argv[5], "w") : NULL;
    if (!strncmp(argv[1], "canon", 5)) {
        const char *name = argv[1][5] ? "canon0" : "canon";
        int n = argv[1][5] ? 218846 : 218814;
        int32_t *canon = load(name, n * 4);
        int32_t *weight = load(argv[1][5] ? "weight0" : "weight",
                               n * 4);
        for (int i = worker; i < n; i += workers) {
            run_one(canon[i], slack, hist, out, weight[i]);
            count++;
        }
    } else if (!strcmp(argv[1], "list")) {
        int c, d, b, i = 0;
        FILE *in = fopen(argv[6], "r");
        if (argc > 9) {
            hard = fopen(argv[7], "w");
            hardmin = atoi(argv[8]);
            hardcap = atoi(argv[9]);
        }
        while (in && fscanf(in, "%d %d %d%*[^\n]", &c, &d, &b) == 3)
            if (i++ % workers == worker) {
                run_one(c, slack, hist, out, 1);
                count++;
            }
    } else {
        int depth = atoi(argv[1]), idx = 0;
        for (int c = 0; c < NCOSET; c++) {
            if (d1[c] != depth || idx++ % workers != worker)
                continue;
            run_one(c, slack, hist, out, 1);
            count++;
        }
    }
    if (out)
        fclose(out);
    if (hard)
        fclose(hard);
    printf("%s slack %d worker %d: %ld cosets\n", argv[1], slack,
           worker, count);
    for (int i = 0; i < 64; i++)
        if (hist[i])
            printf("  bound %d: %ld\n", i == 63 ? -1 : i, hist[i]);
    return 0;
}
