# SporTV and SporTV 2 on Samsung Q70T

Direct playback remains unverified for both channels on the Brazilian QN55Q70TAGXZD. Samsung identifies it as a 2020 Q70T in the Tizen 5.5 model group. Globo lists native Samsung support from 2020. [Samsung model support](https://www.samsung.com/br/support/model/QN55Q70TAGXZD/) · [Samsung model groups](https://developer.samsung.com/smarttv/develop/specifications/tv-model-groups.html) · [Globo device support](https://ajuda.globo.com/old/s/article/Como-baixar-o-aplicativo-Globoplay)

| Item | Evidence |
| --- | --- |
| Tizen application ID | `org.tizen.globoplayapp` was reported on a Brazilian Q60C and a QN90F and was confirmed on the Q70T. [QN90F app inventory](https://github.com/helalaou/AeroTizen/pull/400) |
| Smart Hub store ID | `3202007021424` appears in both this repository and the QN90F inventory. A community catalogue also reports `3201908019022`. Use the installed Tizen application ID for `launchAppControl`. [QN90F app inventory](https://github.com/helalaou/AeroTizen/pull/400) · [Community catalogue](https://github.com/blog-razrabotchika/homebridge-samsung-tizen-applications) |
| `eden_resume` | Samsung wraps the target app's own `action_data` in a JSON `values` field under `PAYLOAD`. Our `samsungDeepLink` uses this for Prime Video with a GTI. No public SporTV `action_data` for Globoplay on Tizen was found. [Samsung Public Preview guide](https://developer.samsung.com/smarttv/develop/guides/smart-hub-preview/implementing-public-preview.html#implementing-public-preview-deep-links) · [Prime Video hardware test](https://github.com/simbasjungles/free-my-tv/issues/483) |
| `view` | Tizen can send a URI using `http://tizen.org/appcontrol/operation/view` and an explicit app ID. The tested request left Bastos TV on screen. [Tizen application controls](https://github.com/Samsung/tizen-docs/blob/master/docs/application/web/guides/app-management/app-controls.md) |

The shelf passes the installed app ID to `TV.launch`. The Watchmode title path in [`web/tv.js`](../web/tv.js) recognizes only Prime Video on Samsung and falls back to a plain launch when there is no recognized title or the AppControl call errors. [`config.xml`](config.xml) already declares `application.launch`. A probe should call the Tizen API directly so the fallback cannot obscure the result. The desktop preview and `WebTitleLinkTest.js` cannot verify playback in Globoplay.

## QN55Q70TAGXZD device findings

SDB and Web Inspector confirmed Tizen 5.5 and two installed Globoplay entries. The visible app is `org.tizen.globoplayapp` version `1.3.72`, with Smart Hub ID `3201908019022` on this TV. The hidden companion is `LnLzvqrcEY.globo` version `6.38.5`. `findAppControl` matched the companion for `eden_resume`. It matched only a Samsung browser for `view` with the SporTV 2 HTTPS URL. The preview metadata was `true` on the visible app and `bg_service` on the companion. This is evidence of a preview integration and does not disclose the channel payload. [Samsung Personal Preview guide](https://developer.samsung.com/smarttv/develop/guides/smart-hub-preview/implementing-personal-preview.html)

The [Globoplay catalogue](https://globoplay.globo.com/catalogo/) links to `7339108` for SporTV and `7339117` for SporTV 2. It supplies a separate channel logo for each. The original SporTV link in the request uses `9045469`, which was also tested as supplied.

| Test | Tizen result | TV picture |
| --- | --- | --- |
| `view` on `org.tizen.globoplayapp`, SporTV URL ending in `9045469` | Accepted | Bastos TV remained on screen, confirmed by the owner. |
| `eden_resume` on `LnLzvqrcEY.globo`, SporTV URL ending in `7339108` under `PAYLOAD.values` | Accepted | Opened the profile picker, then Globoplay home after the owner selected the existing profile. |
| `eden_resume` on `LnLzvqrcEY.globo`, SporTV 2 ID `7339117` under `PAYLOAD.values`, after the earlier profile selection | Accepted | Opened the profile picker again, then Globoplay home. The owner confirmed manual channel selection works. |
| `eden_resume` on `org.tizen.globoplayapp`, SporTV 2 URL ending in `7339117` under `PAYLOAD.values` | Accepted | Opened the profile picker, then Globoplay home after profile selection. |

## Final check for native channel payloads

1. **Globo's published metadata.** The current live pages declare self-referencing canonical URLs and identify the two channels. Their public HTML exposes no Tizen launch metadata. Globo's engineering overview describes separate smart TV implementations without publishing an app launch contract. [SporTV](https://globoplay.globo.com/sportv/ao-vivo/7339108/) · [SporTV 2](https://globoplay.globo.com/sportv-2/ao-vivo/7339117/) · [Globo engineering overview](https://globotech.globo.com/blog/noticia/os-bastidores-tech-do-globoplay.ghtml)
2. **Samsung discovery and previews.** The Q70T's companion declares `bg_service`. Samsung documents that as Personal Preview, where the provider generates the tile data and receives the selected tile's `action_data`. The documented Preview API offers no way for Bastos TV to read another app's tiles. Samsung's Universal Guide and Search feeds also take provider-supplied payloads through managed partner onboarding. [Personal Preview guide](https://developer.samsung.com/smarttv/develop/guides/smart-hub-preview/implementing-personal-preview.html) · [Preview API](https://developer.samsung.com/smarttv/develop/api-references/samsung-product-api-references/preview-api.html) · [Samsung content discovery FAQ](https://developer.samsung.com/smarttv/develop/ai-tv-platform-standards/umd-faq.html)
3. **Public integration reports and catalogues.** JustWatch documents a provider-supplied Tizen `action_data` field and labels that integration deprecated. Community reports identify Globoplay's app and store IDs or demonstrate payloads for other providers. None of the sources checked supplied a verified native payload for either SporTV channel. [JustWatch integration guide](https://apis.justwatch.com/docs/streaming_service/) · [TV launch notes](https://github.com/Seagey/couch-tv/blob/main/docs/SAMSUNG.md) · [Globoplay app inventory](https://github.com/helalaou/AeroTizen/pull/400)

Investigation stopped after these three checks. The observed TV behavior shows that the tested URL and ID forms did not start either channel. A provider-supplied or independently verified channel payload would justify another device test. No shelf targets were added.

## Test on the Q70T

Allow about 10 minutes once a Web Inspector session is available on the installed Bastos TV app. Start after the owner approves the TV session. Confirm that both channels play when selected manually inside Globoplay using the account already on the TV. Then exit the channel so that resuming the last screen cannot look like a successful link. [Globo plan details](https://ajuda.globo.com/article/Quais-os-tipos-de-plano-do-Globoplay)

In the inspector for Bastos TV, run this read-only inventory query and record the Globoplay ID and version with the TV firmware version.

```js
tizen.application.getAppsInfo(function (apps) {
  console.log(apps.filter(function (app) {
    return /globoplay/i.test(app.id + ' ' + app.name);
  }).map(function (app) {
    return { id: app.id, name: app.name, version: app.version };
  }));
}, function (error) {
  console.error(error.name, error.message);
});
```

Define the function below in the same inspector. Call it once per trial with the ID from the inventory. It sends a single request and logs the Tizen callback. Return to Bastos TV with the remote between trials.

```js
function probeSporTV(appId, trial, secondChannel) {
  var id = secondChannel ? '7339117' : '7339108';
  var channel = secondChannel ? 'sportv-2' : 'sportv';
  var url = 'https://globoplay.globo.com/' + channel + '/ao-vivo/' + id + '/';
  var view = 'http://tizen.org/appcontrol/operation/view';
  var resume = 'http://samsung.com/appcontrol/operation/eden_resume';
  var accepted = function () { console.log(trial + ': launch request accepted. Check the TV picture.'); };
  var rejected = function (error) { console.error(trial, error.name, error.message); };

  try {
    if (trial === 'plain') {
      tizen.application.launch(appId, accepted, rejected);
      return;
    }
    var control;
    if (trial === 'view') {
      control = new tizen.ApplicationControl(view, url);
    } else if (trial === 'resume-url' || trial === 'resume-id') {
      var actionData = trial === 'resume-url' ? url : id;
      var payload = new tizen.ApplicationControlData('PAYLOAD', [JSON.stringify({ values: actionData })]);
      control = new tizen.ApplicationControl(resume, null, null, null, [payload]);
    } else {
      throw new Error('Unknown trial: ' + trial);
    }
    tizen.application.launchAppControl(control, appId, accepted, rejected);
  } catch (error) {
    rejected(error);
  }
}
```

1. Run `probeSporTV('org.tizen.globoplayapp', 'plain')` with the confirmed ID to establish ordinary app launch behavior.
2. Try `view`, `resume-url`, and `resume-id` separately. Pass `true` as the third argument for SporTV 2. Try the companion ID for `eden_resume` on this model. The two `resume` values are hypotheses based on the public web route. If Globo supplies a Tizen `action_data` value, test it verbatim inside `values`.
3. For any promising result, repeat from a fresh Globoplay launch and again while Globoplay is already open on a different screen or channel. Record the callback and what appears on the TV. The shortcut passes only if it starts live SporTV inside Globoplay without another remote press. The browser, app home, and channel details are distinct outcomes.

## Shelf integration after verification

Add a configured shortcut with its own stable shelf ID, a bundled logo in `web/icons/`, and the verified native target. Make it available in the existing Shelf editor when the target app is installed. Keep the synthetic entry out of streaming service discovery and route its activation through `TV.launch` only when selected. Reuse the existing tile renderer, focus order and preference storage. Keep launch errors explicit so a plain Globoplay launch cannot pass as live SporTV playback.
