import assert from 'node:assert/strict';
import {test} from 'node:test';
import {knitChart} from '../web/scarf.js';

test('each wait becomes a 12-row patch with 17 stitches across and alternating gold trim', () => {
  for (const days of [3, 7, 30, 90]) {
    const {rows} = knitChart(days);
    assert.equal(rows.length, 12);
    rows.forEach((row, index) => {
      assert.match(row, /^[.GC]{17}$/);
      assert.deepEqual([...row].flatMap((c, i) => c === 'G' ? [i + 1] : []),
        index % 2 ? [2, 16] : [2, 4, 14, 16]);
    });
  }
});

test('read from the cast-on end, the cream stitches match the pictured motifs', () => {
  const patches = [6, 7, 29, 30, 89, 90].map(knitChart);
  assert.deepEqual(patches.map(p => p.name), ['heart', 'tree', 'tree', 'letter', 'letter', 'snowflake']);
  const motif = chart => Array.from({length: 7}, (_, i) =>
    chart.rows.map(row => row[i + 5]).join('').slice(2, 10));
  assert.deepEqual(motif(patches[0]), ['.CC..CC.', 'CCCCCCCC', 'CCCCCCCC', '.CCCCCC.', '..CCCC..', '...CC...', '........']);
  assert.equal(motif(patches[1])[5], 'CCCCCCCC');
  assert.equal(motif(patches[3])[1], 'CC....CC');
  assert.equal(motif(patches[5])[0], 'C..CC..C');
});

test('two waits in the same band leave no exact length or mail in the chart', () => {
  assert.deepEqual(knitChart(90), knitChart(365));
  assert.deepEqual(Object.keys(knitChart(90)).sort(), ['colour', 'name', 'rows']);
});
