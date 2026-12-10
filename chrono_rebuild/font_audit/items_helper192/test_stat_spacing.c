#include <assert.h>
#include <stdio.h>
#include "stat_groups.h"

static int measure(void *context, unsigned ch, struct sg_metric *metric)
{
    (void)context;
    if (ch == '1' || ch == '.') {
        *metric = (struct sg_metric){5, 1, 3};
    } else {
        *metric = (struct sg_metric){8, 0, ch == '8' ? 8 : 7};
    }
    return 1;
}

static void add_field(struct sg_plan *plan, unsigned field, unsigned value)
{
    unsigned y = sg_y(field) << 16;
    unsigned digits = value >= 100 ? 3 : value >= 10 ? 2 : 1;
    for (unsigned slot = 0; slot < digits; ++slot) {
        unsigned digit = value % 10;
        unsigned x = sg_right[field] - 8 * slot + (digit == 1);
        unsigned width = digit == 1 ? 6 : digit == 0 || digit == 6 ? 7 : 8;
        uint32_t packet[] = {0x64000000, y | x, 0x34f60000 | sg_num[digit],
                             (10u << 16) | width};
        assert(sg_add(plan, packet, 4, 0x6d));
        value /= 10;
    }
    uint32_t label[] = {0x64000000, y | sg_lx[field],
                        0x18320000 | sg_uv[field], (10u << 16) | sg_lw[field]};
    assert(sg_add(plan, label, 4, 0x6c));
}

static void check_layout(const struct sg_plan *plan, int label_gap,
                         int column_gap, int width)
{
    int next_left = 48;
    for (unsigned column = 0; column < 3; ++column) {
        int pair_right = 0;
        for (unsigned field = column; field < SG_FIELDS; field += 3) {
            const struct sg_field *line = &plan->f[field];
            int x, advance, low, high;
            int y = field < 3 ? 45 : 56;
            assert(sg_measure(measure, NULL, sg_labels[field], &advance, &low, &high));
            assert(sg_place(plan, sg_labels[field], sg_lx[field], y, measure, NULL, &x));
            assert(x + low == next_left);
            int preceding_right = x + high + label_gap;
            for (unsigned slot = line->count; slot-- > 0;) {
                const struct sg_digit *digit = &line->digit[slot];
                const char text[] = {digit->ch, 0};
                struct sg_metric glyph;
                assert(measure(NULL, digit->ch, &glyph));
                assert(sg_place(plan, text, digit->sx, y, measure, NULL, &x));
                assert(x + glyph.lo >= preceding_right);
                preceding_right = x + glyph.hi;
            }
            if (field == column)
                pair_right = preceding_right;
            assert(preceding_right == pair_right);
            assert(pair_right <= 48 + width);
        }
        next_left = pair_right + column_gap;
    }
}

int main(void)
{
    const unsigned peers[] = {9, 11, 888, 111, 0, 88};
    for (unsigned field = 0; field < SG_FIELDS; ++field) {
        for (unsigned value = 0; value < 1000; ++value) {
            struct sg_plan plan;
            sg_reset(&plan);
            for (unsigned other = SG_FIELDS; other-- > 0;)
                add_field(&plan, other, other == field ? value : peers[other]);
            assert(sg_finish_bounded(&plan, measure, NULL, 3, 5, 188));
            check_layout(&plan, 3, 5, 188);
            assert(sg_finish(&plan, measure, NULL));
            check_layout(&plan, 1, 4, 165);
        }
    }
    struct sg_plan plan;
    sg_reset(&plan);
    for (unsigned field = 0; field < SG_FIELDS - 1; ++field)
        add_field(&plan, field, 888);
    assert(!sg_finish(&plan, measure, NULL) && !plan.ready);
    add_field(&plan, SG_FIELDS - 1, 888);
    assert(!sg_finish_bounded(&plan, measure, NULL, 24, 24, 165) && !plan.ready);
    assert(sg_finish_bounded(&plan, measure, NULL, 3, 5, 188));
    check_layout(&plan, 3, 5, 188);
    add_field(&plan, SG_FIELDS - 1, 0);
    assert(!sg_finish(&plan, measure, NULL) && !plan.ready);
    puts("Status stat spacing passes 12,000 guarded layout cases");
    return 0;
}
