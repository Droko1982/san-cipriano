/* Trip calculator (templates/includes/_calculator.html). Prices come from #assistant-data. */
(function () {
    'use strict';

    // Everything the calculator shows, in COP. Same rules as trip() in apps/content/packages.py
    function trip(people, nights, guide, data) {
        var stay = nights * data.night.price * people, tour = guide ? data.guide.price * people : 0;
        var deposit = (nights * data.night.deposit + (guide ? data.guide.deposit : 0)) * people;
        var local = data.local * people;
        return { stay: stay, guide: tour, local: local, trip: stay + tour + local, each: (stay + tour + local) / people,
            deposit: deposit, paypal: deposit + data.paypalFee, balance: stay + tour - deposit };
    }

    if (typeof module !== 'undefined') { module.exports = { trip: trip }; return; }

    var root = document.querySelector('[data-calc]'), source = document.getElementById('assistant-data');
    if (!root || !source) return;
    var data = JSON.parse(source.textContent), t = data.text;
    var state = { people: 2, nights: 2, guide: true };
    var limits = { people: [1, 100], nights: [0, data.maxNights] };
    var guideBox = root.querySelector('[data-calc-guide]'), wa = root.querySelector('[data-calc-wa]');
    var all = function (selector) { return Array.prototype.slice.call(root.querySelectorAll(selector)); };

    function cop(n) { return '$' + String(n).replace(/\B(?=(\d{3})+$)/g, '.'); }
    function count(n, one, many) { return n + ' ' + (n === 1 ? one : many); }

    function render() {
        var r = trip(state.people, state.nights, state.guide, data);
        var people = count(state.people, t.person1, t.personN);
        var out = { people: state.people, nights: state.nights,
            stayDetail: cop(data.night.price) + ' × ' + count(state.nights, t.night1, t.nightN) + ' × ' + people,
            guideDetail: cop(data.guide.price) + ' × ' + people, localDetail: cop(data.local) + ' × ' + people };
        Object.keys(r).forEach(function (k) { out[k] = cop(r[k]); });
        all('[data-calc-out]').forEach(function (el) { el.textContent = out[el.getAttribute('data-calc-out')]; });
        all('[data-calc-row]').forEach(function (el) { el.style.display = r[el.getAttribute('data-calc-row')] ? '' : 'none'; });
        var booking = state.nights > 0 || state.guide;
        all('[data-calc-view]').forEach(function (el) {
            el.hidden = (el.getAttribute('data-calc-view') === 'package') !== booking;
        });
        all('[data-calc-example]').forEach(function (el) {
            var on = el.getAttribute('data-calc-example') === state.nights + ',' + (state.guide ? 1 : 0);
            el.setAttribute('aria-pressed', String(on));
        });
        all('[data-calc-step]').forEach(function (el) {
            var step = el.getAttribute('data-calc-step').split(','), limit = limits[step[0]];
            el.disabled = state[step[0]] === limit[step[1] < 0 ? 0 : 1];
            el.style.opacity = el.disabled ? 0.4 : 1;
        });
        guideBox.checked = state.guide;
        wa.setAttribute('data-wa-plan', state.nights ? (state.guide ? 'stay_guide' : 'stay') : 'guide');
        wa.setAttribute('data-wa-people', state.people);
        wa.setAttribute('data-wa-nights', state.nights);
    }

    root.addEventListener('click', function (e) {
        var el = e.target.closest('[data-calc-step],[data-calc-example]');
        if (!el) return;
        if (el.hasAttribute('data-calc-step')) {
            var step = el.getAttribute('data-calc-step').split(','), limit = limits[step[0]];
            state[step[0]] = Math.min(limit[1], Math.max(limit[0], state[step[0]] + Number(step[1])));
        } else {
            var example = el.getAttribute('data-calc-example').split(',');
            state.nights = Number(example[0]);
            state.guide = example[1] === '1';
        }
        render();
    });
    guideBox.addEventListener('change', function () { state.guide = guideBox.checked; render(); });

    function selectText(el) {
        var range = document.createRange(), selection = window.getSelection();
        range.selectNodeContents(el); selection.removeAllRanges(); selection.addRange(range);
    }
    all('[data-copy]').forEach(function (el) {
        var label = el.textContent;
        el.addEventListener('click', function () {
            var done = function () {
                el.textContent = '✓ ' + t.copied;
                setTimeout(function () { el.textContent = label; }, 2500);
            };
            // Older browsers: select the number so it can be copied by hand
            var manual = function () { selectText(el.parentNode.querySelector('strong:last-of-type')); };
            if (navigator.clipboard) navigator.clipboard.writeText(el.getAttribute('data-copy')).then(done, manual);
            else manual();
        });
    });

    // Opens the installed app; without it, Android goes to the store. iOS always goes through the App Store page.
    var app = root.querySelector('[data-nequi-app]'), ua = navigator.userAgent;
    if (/Android/i.test(ua)) app.href = 'intent://#Intent;action=android.intent.action.MAIN;category=android.intent.category.LAUNCHER;package=com.nequi.MobileApp;S.browser_fallback_url=' +
        encodeURIComponent('https://play.google.com/store/apps/details?id=com.nequi.MobileApp') + ';end';
    else if (/iPhone|iPad/i.test(ua)) app.href = 'https://apps.apple.com/co/app/nequi-colombia/id1075378688';
    app.hidden = !/Android|iPhone|iPad/i.test(ua);

    all('[data-calc-js]').forEach(function (el) { el.hidden = false; });
    render();
})();
