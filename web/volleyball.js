/* Volleyball API snapshots and match-specific broadcast listings. No requests until the section is opened. */
var Volleyball = (function () {
  'use strict';
  var key = CONFIG.volleyballKey || '', storage = 'fmtv.volleyball.v1';
  var MINUTE = 60000, DAY = 1440 * MINUTE, DAILY_LIMIT = 18, LIVE_MAX_AGE = 40 * MINUTE;
  var cache, pending = false, outcome = '';
  function load() {
    if (cache) return;
    cache = {};
    try { cache = JSON.parse(localStorage.getItem(storage)) || {}; } catch (e) {}
    cache.feeds = cache.feeds || {};
  }

  // The API uses separate season IDs, even for competitions with identical names.
  var leagues = {
    cp_sk8whs96: 'Brazilian Superliga · Men', cp_m3de4119: 'Brazilian Superliga · Women',
    cp_jgpx4dnr: 'Club World Championship · Men', cp_zgr58bwy: 'Club World Championship · Women',
    cp_njx0pstd: 'Volleyball Nations League · Men', cp_e1hjjwht: 'Volleyball Nations League · Women'
  };

  if (CONFIG.q70t) {
    var englishLeagues = {};
    for (var id in leagues) englishLeagues[leagues[id]] = id;
    leagues.cp_sk8whs96 = 'Superliga Masculina';
    leagues.cp_m3de4119 = 'Superliga Feminina';
    leagues.cp_jgpx4dnr = 'Mundial de Clubes Masculino';
    leagues.cp_zgr58bwy = 'Mundial de Clubes Feminino';
    leagues.cp_njx0pstd = 'Liga das Na\u00e7\u00f5es Masculina';
    leagues.cp_e1hjjwht = 'Liga das Na\u00e7\u00f5es Feminina';
  }

  // Official CBV match listings. Attach a label only to the verified fixture at its announced time.
  var broadcasts = {
    mt_sadv3vk3: ['2026-12-11T21:30:00Z', 'SporTV 2'],
    mt_zk8erf3e: ['2026-12-12T00:00:00Z', 'ge tv · YouTube', 'DqVy3D3WlDo'],
    mt_dpktvtyq: ['2026-12-12T00:00:00Z', 'SporTV 2'],
    mt_stv1vxxc: ['2026-12-12T21:30:00Z', 'SporTV 1'],
    mt_xyn6eq21: ['2026-12-13T00:00:00Z', 'SporTV 1']
  };

  function tournamentBroadcast(id, day) {
    if (day >= '2026-12-09' && day <= '2026-12-13' && isItapema(id)) return 'VBTV';
    if (day >= '2026-12-08' && day <= '2026-12-13' && id === 'cp_zgr58bwy') return 'SporTV 2';
    return '';
  }

  // Verified in the federation's match schedule and the broadcaster's own YouTube listing.
  var official = [{
    id: 'cwch-2026-jakarta-cruzeiro', discipline: 'indoor', competition: leagues.cp_jgpx4dnr,
    a: 'Jakarta Bhayangkara Presisi', b: 'Sada Cruzeiro', start: Date.parse('2026-12-16T16:00:00Z'),
    broadcast: 'ge tv · YouTube', video: 'mUYcbJTlNvI'
  }];

  function isItapema(id) { return id === 'cp_p8e8b4aq' || id === 'cp_e9e71qwy'; }
  function date(at) { return new Date(at).toISOString().slice(0, 10); }
  function save() { try { localStorage.setItem(storage, JSON.stringify(cache)); } catch (e) {} }

  function match(m) {
    if (!m || !/^mt_[a-z0-9]+$/.test(m.id) || (m.discipline !== 'indoor' && m.discipline !== 'beach') ||
        (m.status !== 'live' && m.status !== 'scheduled')) return null;
    var a = m.team_a && m.team_a.name, b = m.team_b && m.team_b.name, comp = m.competition;
    if (typeof a !== 'string' || !a.trim() || typeof b !== 'string' || !b.trim() || !comp || typeof comp.name !== 'string' || !comp.name) return null;
    var day = /^\d{4}-\d\d-\d\d$/.test(m.date) ? m.date : '';
    var time = /^\d\d:\d\d$/.test(m.time_local) ? m.time_local : '';
    // The Itapema schedules explicitly use UTC−03:00. Other events need the provider's UTC offset.
    var offset = m.utc_offset || (isItapema(comp.id) ? '-03:00' : '');
    var start = Date.parse(m.start_utc);
    if (!isFinite(start) && day && time && /^[+-]\d\d:\d\d$/.test(offset)) start = Date.parse(day + 'T' + time + ':00' + offset);
    if (!isFinite(start) && !day) return null;
    var channel = broadcasts[m.id];
    if (channel && start !== Date.parse(channel[0])) channel = null;
    return {id: m.id, discipline: m.discipline, competition: leagues[comp.id] || comp.name,
      a: a.trim(), b: b.trim(), start: isFinite(start) ? start : null, day: day, time: time, live: m.status === 'live',
      broadcast: channel ? channel[1] : tournamentBroadcast(comp.id, day), video: channel && channel[2] || ''};
  }

  function sameFixture(a, b) {
    return a.start === b.start && a.competition === b.competition &&
      /jakarta/i.test(a.a + a.b) && /sada cruzeiro/i.test(a.a + a.b);
  }

  function matchTime(m) { return m.start === null ? Date.parse(m.day + 'T23:59:59Z') : m.start; }
  function visibleUntil(m) { return matchTime(m) + (m.video ? 180 * MINUTE : 0); }

  function snapshot(now) {
    var checked = liveAt(now);
    var out = {indoor: [], beach: [], expires: checked ? checked + LIVE_MAX_AGE : 0};
    var seen = {}, feeds = cache.feeds;
    function add(m) {
      if (!m || !out[m.discipline] || seen[m.id]) return;
      var at = matchTime(m);
      if ((!m.live && visibleUntil(m) <= now) || at > now + 7 * DAY) return;
      if (m.live && m.start !== null && (m.start > now || m.start < now - 6 * 60 * MINUTE)) return;
      if (m.live && m.start === null && at < now - DAY) return;
      if (CONFIG.q70t && englishLeagues[m.competition]) m.competition = leagues[englishLeagues[m.competition]];
      seen[m.id] = true;
      out[m.discipline].push(m);
    }
    var live = feeds.live;
    if (checked) live.matches.forEach(add);
    Object.keys(feeds).forEach(function (name) {
      var feed = feeds[name];
      if (name !== 'live' && now >= feed.at && now - feed.at < DAY) feed.matches.forEach(add);
    });
    official.forEach(function (listing) {
      var rows = out[listing.discipline];
      for (var i = 0; i < rows.length; i++) {
        if (!sameFixture(rows[i], listing)) continue;
        rows[i] = {id: rows[i].id, discipline: rows[i].discipline, competition: listing.competition,
          a: rows[i].a, b: rows[i].b, start: rows[i].start, live: rows[i].live,
          broadcast: listing.broadcast, video: listing.video};
        return;
      }
      add(listing);
    });
    ['indoor', 'beach'].forEach(function (kind) {
      out[kind].sort(function (a, b) {
        return Number(!!b.live) - Number(!!a.live) || matchTime(a) - matchTime(b);
      });
      out[kind] = out[kind].slice(0, 36);
      out[kind].forEach(function (m) {
        if (m.live) return;
        var until = visibleUntil(m);
        if (!out.expires || until < out.expires) out.expires = until;
      });
    });
    return out;
  }

  function liveAt(now) {
    load();
    var live = cache.feeds.live;
    return live && now >= live.at && now - live.at < LIVE_MAX_AGE ? live.at : 0;
  }

  function routes(now) {
    var today = date(now), yesterday = date(now - DAY), end = date(now + 7 * DAY);
    // The filters use venue dates, so a match after UTC midnight can still be on yesterday's calendar.
    var span = '&from=' + yesterday + '&to=' + end;
    var scheduled = '?status=scheduled&per_page=50' + span;
    var requests = [['live', '?status=live&per_page=50&from=' + yesterday + '&to=' + date(now + DAY), 20],
      ['beach', scheduled + '&discipline=beach', 180]];
    function league(id) { requests.push([id, scheduled + '&competition=' + id, 240]); }
    if (today <= '2027-05-31') { league('cp_sk8whs96'); league('cp_m3de4119'); }
    if (end >= '2026-12-15' && today <= '2026-12-20') league('cp_jgpx4dnr');
    if (end >= '2026-12-08' && today <= '2026-12-13') league('cp_zgr58bwy');
    if (end >= '2027-06-01' && today <= '2027-08-15') { league('cp_e1hjjwht'); league('cp_njx0pstd'); }
    return requests;
  }

  function refresh(visible, changed) {
    if (!key || pending || !visible()) return;
    load();
    var now = Date.now(), day = date(now);
    if (cache.day !== day) { cache.day = day; cache.calls = 0; }
    var tried = cache.tried || (cache.tried = {});
    var queue = routes(now).filter(function (r) {
      return !tried[r[0]] || now < tried[r[0]] || now - tried[r[0]] >= r[2] * MINUTE;
    });
    if (!queue.length) return;
    if (cache.calls >= DAILY_LIMIT || now < (cache.retryAt || 0)) return;
    pending = true;
    var failed = false;
    function next() {
      if (!visible() || !queue.length || cache.calls >= DAILY_LIMIT || Date.now() < (cache.retryAt || 0)) {
        pending = false;
        outcome = failed ? (CONFIG.q70t ? 'Agenda parcialmente indispon\u00edvel' : 'Some schedule data is unavailable') : '';
        changed();
        return;
      }
      var r = queue.shift(), xhr = new XMLHttpRequest(), at = Date.now();
      tried[r[0]] = at;
      cache.calls++;
      save();
      function completed() {
        if (xhr.status === 429) {
          var reset = Date.parse(xhr.getResponseHeader('X-Quota-Reset')) || 0;
          var delay = Number(xhr.getResponseHeader('Retry-After')) || 30 * 60;
          cache.retryAt = Math.max(Date.now() + delay * 1000, reset);
        }
        if (xhr.status === 401 || xhr.status === 403) cache.retryAt = Date.now() + 4 * 60 * MINUTE;
        var valid = false;
        if (xhr.status === 200) {
          try {
            var data = JSON.parse(xhr.responseText).data;
            if (Array.isArray(data)) {
              cache.feeds[r[0]] = {at: at, matches: data.map(match).filter(function (m) { return m && m.live === (r[0] === 'live'); })};
              valid = true;
            }
          } catch (e) {}
        }
        failed = failed || !valid;
        save();
        next();
      }
      try {
        xhr.open('GET', 'https://api.volleyballapi.com/v1/matches' + r[1], true);
        xhr.timeout = 8000;
        xhr.setRequestHeader('X-API-Key', key);
        xhr.onload = xhr.onerror = xhr.ontimeout = completed;
        xhr.send();
      } catch (e) { completed(); }
    }
    next();
  }

  return {
    enabled: !!key,
    snapshot: snapshot,
    liveAt: liveAt,
    refresh: refresh,
    status: function () { return pending && CONFIG.q70t ? 'Atualizando agenda\u2026' : pending ? 'Updating schedule…' : outcome; }
  };
})();
