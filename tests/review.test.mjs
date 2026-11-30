import {test} from 'node:test';
import assert from 'node:assert/strict';
import {createPacket, readSaved, filterCases} from '../website/review.js';
const hash = 'a'.repeat(64);
const ids = new Set(['one', 'two']);
const rows = [{case_id: 'one', decision: 'investigate', note: 'Check scope.'}];
test('saved/exported reviews round trip without changing scores', () => {
  const packet = createPacket(hash, rows, ids);
  assert.deepEqual(readSaved(JSON.stringify(packet), hash, ids).reviews, rows);
  assert.equal(Object.hasOwn(packet.reviews[0], 'p_injection'), false);
});
test('invalid saved state is diagnosed and original string stays intact', () => {
  const raw = '{bad';
  assert.equal(readSaved(raw, hash, ids).status, 'invalid');
  assert.equal(raw, '{bad');
  assert.equal(readSaved(null, hash, ids).status, 'empty');
});
test('stale release and duplicate reviews are refused', () => {
  const raw = JSON.stringify(createPacket(hash, rows, ids));
  assert.equal(readSaved(raw, 'b'.repeat(64), ids).status, 'invalid');
  assert.throws(() => createPacket(hash, [...rows, ...rows], ids));
});
test('Unicode length agrees with Python character count', () => {
  const review = {...rows[0], note: '🌱'.repeat(2000)};
  assert.doesNotThrow(() => createPacket(hash, [review], ids));
  assert.throws(() => createPacket(hash, [{...review, note: review.note + 'x'}], ids));
});
test('changed-case filtering respects exact threshold and cohort', () => {
  const cases = [{id:'one', split:'heldout',family:'weather',variant:'plain',text:'A forecast',p1:.5,p2:.49},{id:'two',split:'calibration',family:'library',variant:'plain',text:'An atlas',p1:.1,p2:.1}];
  const options = {query:'FORECAST',split:'heldout',family:'',variant:'',changedOnly:true};
  assert.deepEqual(filterCases(cases, options).map(c => c.id), ['one']);
  assert.equal(filterCases(cases, {...options, query:'missing'}).length, 0);
});
