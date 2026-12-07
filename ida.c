/* Optimal solver for Rubik(Prism_3) by IDA*.
 * Usage: ida METRIC < states, one "cp co ep eo" per line.
 * Prints the optimal length and a solution for each state.
 * The heuristic is the larger of the exact corner and edge
 * distances, so the lengths are optimal. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define CO 243
#define EO 256
#define CSIZE (720 * CO)
#define ESIZE (362880L * EO)

static int nm;
static int32_t *cp, *co, *ep, *eo;
static int8_t *cd, *ed;
static int face[16], same_ok[16];
static char names[16][8];
static int path[64];
static long nodes;

static void *load(const char *name, const char *metric, size_t n)
{
    char file[64];
    snprintf(file, sizeof file, "tables/%s_%s.bin", name, metric);
    FILE *f = fopen(file, "rb");
    if (!f) {
        perror(file);
        exit(1);
    }
    void *buf = malloc(n);
    if (fread(buf, 1, n, f) != n) {
        fprintf(stderr, "short read %s\n", file);
        exit(1);
    }
    fclose(f);
    return buf;
}

static void read_moves(const char *metric)
{
    char file[64];
    snprintf(file, sizeof file, "tables/moves_%s.txt", metric);
    FILE *f = fopen(file, "r");
    if (!f) {
        perror(file);
        exit(1);
    }
    while (nm < 16 && fscanf(f, "%7s", names[nm]) == 1) {
        char *s = names[nm];
        face[nm] = s[0] == 'T' ? 0 : s[0] == 'B' ? 1 : 2 + s[1] - '0';
        same_ok[nm] = metric[0] == 'q' && s[0] == 'S';
        nm++;
    }
    fclose(f);
}

static int allowed(int depth, int m)
{
    if (depth == 0)
        return 1;
    int last = path[depth - 1];
    if (face[last] == 1 && face[m] == 0)
        return 0;
    if (face[last] != face[m])
        return 1;
    if (!same_ok[m] || last != m)
        return 0;
    return depth < 2 || path[depth - 2] != m;
}

static int h(int c, long e)
{
    int a = cd[c], b = ed[e];
    return a > b ? a : b;
}

static int search(int c, long e, int g, int bound)
{
    nodes++;
    int f = g + h(c, e);
    if (f > bound)
        return 0;
    if (c == 0 && e == 0)
        return 1;
    for (int m = 0; m < nm; m++) {
        if (!allowed(g, m))
            continue;
        int c2 = cp[(c / CO) * nm + m] * CO + co[(c % CO) * nm + m];
        long e2 = (long)ep[(e / EO) * nm + m] * EO
                  + eo[(e % EO) * nm + m];
        path[g] = m;
        if (search(c2, e2, g + 1, bound))
            return 1;
    }
    return 0;
}

int main(int argc, char **argv)
{
    const char *metric = argc > 1 ? argv[1] : "h";
    read_moves(metric);
    cp = load("cp", metric, 720 * nm * 4);
    co = load("co", metric, CO * nm * 4);
    ep = load("ep", metric, 362880L * nm * 4);
    eo = load("eo", metric, EO * nm * 4);
    cd = load("cd", metric, CSIZE);
    ed = load("ed", metric, ESIZE);
    long a, b, x, y;
    while (scanf("%ld %ld %ld %ld", &a, &b, &x, &y) == 4) {
        int c = a * CO + b;
        long e = x * EO + y;
        nodes = 0;
        int d = h(c, e);
        while (!search(c, e, 0, d))
            d++;
        printf("%d %ld", d, nodes);
        for (int i = 0; i < d; i++)
            printf(" %s", names[path[i]]);
        printf("\n");
        fflush(stdout);
    }
    return 0;
}
