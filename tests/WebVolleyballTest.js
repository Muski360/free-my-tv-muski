'use strict';
var assert = require('assert'), fs = require('fs'), path = require('path'), vm = require('vm');
var code = fs.readFileSync(path.join(__dirname, '..', 'web', 'volleyball.js'), 'utf8');
var minute = 60000, start = Date.parse('2026-12-11T20:30:00Z');

function fixture(id, status, startUtc, fields) {
  return Object.assign({id: id, discipline: 'indoor', status: status, start_utc: startUtc,
    date: '2026-12-11', competition: {id: 'cp_sk8whs96', name: 'Superliga'},
    team_a: {name: 'Montes Claros'}, team_b: {name: 'Minas'}, score: {a: 25, b: 18}, sets: []}, fields);
}

var sportv = fixture('mt_sadv3vk3', 'scheduled', '2026-12-11T21:30:00Z');
var youtube = fixture('mt_zk8erf3e', 'scheduled', '2026-12-12T00:00:00Z', {
  team_a: {name: 'Monte Carmelo'}, team_b: {name: 'Sesi'}});
var beach = fixture('mt_beach', 'live', null, {discipline: 'beach', time_local: '17:00',
  competition: {id: 'cp_p8e8b4aq', name: 'Itapema'}, team_a: {name: 'André/George'}, team_b: {name: 'Evandro/Arthur'}});

function session(handler, storage, key) {
  var now = start, calls = [], updates = 0;
  function Clock(ms) { return new Date(ms); }
  Clock.now = function () { return now; };
  Clock.parse = Date.parse;
  function Request() {}
  Request.prototype.open = function (method, url) { this.url = new URL(url); };
  Request.prototype.setRequestHeader = function (name, value) { assert.strictEqual(name, 'X-API-Key'); assert.strictEqual(value, key); };
  Request.prototype.getResponseHeader = function (name) { return this.headers[name] || null; };
  Request.prototype.send = function () {
    var q = this.url.searchParams, result = handler(q);
    assert.strictEqual(this.url.origin, 'https://api.volleyballapi.com');
    assert.strictEqual(this.url.pathname, '/v1/matches');
    assert.strictEqual(q.get('per_page'), '50');
    assert.strictEqual(q.get('cursor'), null);
    calls.push(q);
    this.status = result.status || 200;
    this.headers = result.headers || {};
    this.responseText = JSON.stringify({data: result.data || [], meta: {next_cursor: 'unused'}});
    this.onload();
  };
  var ctx = {CONFIG: {volleyballKey: key}, Date: Clock, XMLHttpRequest: Request,
    localStorage: {getItem: function (id) { return storage[id] || null; }, setItem: function (id, value) { storage[id] = value; }}};
  vm.runInNewContext(code, ctx, {filename: 'web/volleyball.js'});
  return {api: ctx.Volleyball, calls: calls, snapshot: function () { return ctx.Volleyball.snapshot(now); },
    time: function (ms) { now = ms; }, updates: function () { return updates; },
    open: function (visible) { ctx.Volleyball.refresh(visible || function () { return true; }, function () { updates++; }); }};
}

var storage = {};
function response(q) {
  if (q.get('status') === 'live') return {data: [beach, sportv]};
  if (q.get('competition') === 'cp_sk8whs96') return {data: [sportv, youtube,
    fixture('mt_finished', 'finished', sportv.start_utc), fixture('mt_tba', 'scheduled', null, {team_b: null}),
    fixture('mt_dpktvtyq', 'scheduled', '2026-12-12T01:00:00Z'), fixture('mt_wrongfeed', 'live', beach.start_utc)]};
  return {};
}
var test = session(response, storage, 'local-test');
assert.strictEqual(test.calls.length, 0);
test.open(function () { return false; });
assert.strictEqual(test.calls.length, 0);
test.open();
assert.strictEqual(test.calls.length, 6);
assert.strictEqual(test.updates(), 1);
var data = test.snapshot();
var listed = data.indoor.filter(function (m) { return m.id === sportv.id; })[0];
assert.strictEqual(listed.broadcast, 'SporTV 2');
assert.strictEqual(listed.video, '');
assert.strictEqual(listed.live, false);
assert.strictEqual(data.indoor.find(function (m) { return m.id === youtube.id; }).video, 'DqVy3D3WlDo');
assert.strictEqual(data.indoor.find(function (m) { return m.id === 'mt_dpktvtyq'; }).broadcast, '');
assert.strictEqual(data.indoor.length, 4);
assert.strictEqual(data.beach[0].start, Date.parse('2026-12-11T20:00:00Z'));
assert.strictEqual(data.beach[0].broadcast, 'VBTV');
assert.strictEqual(data.beach[0].live, true);
assert.strictEqual(/"score"|"sets"|local-test/.test(JSON.stringify(storage)), false);
test.open();
assert.strictEqual(test.calls.length, 6);
test.time(start + 40 * minute);
assert.strictEqual(test.snapshot().beach.length, 0);
assert.strictEqual(test.calls.length, 6);
test.open();
assert.strictEqual(test.calls.length, 7);
test.time(Date.parse('2026-12-12T00:05:00Z'));
assert.strictEqual(test.snapshot().indoor.find(function (m) { return m.id === youtube.id; }).live, false);

var quota = {}, capped = session(response, quota, 'local-test');
capped.time(Date.parse('2026-12-11T00:05:00Z'));
for (var i = 0; i < 60; i++) {
  capped.time(Date.parse('2026-12-11T00:05:00Z') + i * 20 * minute);
  capped.open();
}
assert.strictEqual(capped.calls.length, 18);
var restarted = session(response, quota, 'local-test');
restarted.open();
assert.strictEqual(restarted.calls.length, 0);
restarted.time(Date.parse('2026-12-12T00:05:00Z'));
restarted.open();
assert.ok(restarted.calls.length > 0);
assert.strictEqual(restarted.calls[0].get('from'), '2026-12-11');

var midnight = session(response, {}, 'local-test');
midnight.time(Date.parse('2026-12-11T23:58:00Z'));
midnight.open();
var beforeMidnight = midnight.calls.length;
midnight.time(Date.parse('2026-12-12T00:02:00Z'));
midnight.open();
assert.strictEqual(midnight.calls.length, beforeMidnight);

var limited = session(function () { return {status: 429, headers: {'Retry-After': '3600'}}; }, {}, 'local-test');
limited.open();
assert.strictEqual(limited.calls.length, 1);
limited.time(start + 30 * minute);
limited.open();
assert.strictEqual(limited.calls.length, 1);
limited.time(start + 61 * minute);
limited.open();
assert.strictEqual(limited.calls.length, 2);

var hidden = session(response, {}, 'local-test');
hidden.open(function () { return hidden.calls.length === 0; });
assert.strictEqual(hidden.calls.length, 1);
var disabled = session(response, {}, '');
disabled.open();
assert.strictEqual(disabled.api.enabled, false);
assert.strictEqual(disabled.calls.length, 0);

console.log('Volleyball fixture, broadcast, cache and quota checks passed.');
