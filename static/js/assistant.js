/* Site assistant: fixed answers + WhatsApp form that requires people, nights and a question.
   Data comes from apps/core/templatetags/assistant.py through #assistant-data. */
(function () {
    'use strict';

    function normalize(text) {
        return (text || '').toLowerCase().normalize('NFD').replace(/\p{M}/gu, '');
    }

    function words(text) {
        return normalize(text).match(/[\p{L}\p{N}]+/gu) || [];
    }

    // Same rule as apps/visitors/questions.py
    function isConcrete(text, data) {
        var list = words(text);
        return list.length >= data.minWords && list.some(function (w) {
            return w.length > 1 && data.generic.indexOf(w) === -1;
        });
    }

    // Keywords match from the start of a word. General prices only win when nothing else matches.
    function findTopic(text, topics) {
        var haystack = ' ' + words(text).join(' ');
        var best = null, bestScore = 0;
        topics.forEach(function (topic) {
            var score = 0;
            topic.k.forEach(function (keyword) {
                var needle = ' ' + words(keyword).join(' ');
                // Short keywords ("car", "rio", "pet") must be the whole word, or its plural.
                var hit = needle.length <= 5
                    ? (haystack + ' ').indexOf(needle + ' ') > -1 || (haystack + ' ').indexOf(needle + 's ') > -1
                    : haystack.indexOf(needle) > -1;
                if (hit) score += needle.indexOf(' ', 1) > -1 ? 3 : 2;
            });
            if (topic.id === 'prices' && score) score = 1;
            if (score > bestScore) { best = topic; bestScore = score; }
        });
        return best;
    }

    function cop(amount) {
        return '$' + String(amount).replace(/\B(?=(\d{3})+$)/g, '.');
    }

    // Same calculation as quote() in apps/content/packages.py
    function quote(id, nights, people, data) {
        var p = data.packages[id];
        var n = p.sleeps ? nights : 0, g = p.guide ? 1 : 0;
        var total = (n * data.night.price + g * data.guide.price) * people;
        var deposit = (n * data.night.deposit + g * data.guide.deposit) * people;
        return { total: total, deposit: deposit, balance: total - deposit };
    }

    var NUMBERS = {
        un: 1, una: 1, uno: 1, one: 1, une: 1, eine: 1, einer: 1, uma: 1, um: 1,
        dos: 2, two: 2, deux: 2, zwei: 2, due: 2, duas: 2, dois: 2, tres: 3, three: 3, trois: 3, drei: 3, tre: 3,
        cuatro: 4, four: 4, quatre: 4, vier: 4, quattro: 4, quatro: 4, cinco: 5, five: 5, cinq: 5, funf: 5, cinque: 5,
        seis: 6, six: 6, sechs: 6, sei: 6, siete: 7, seven: 7, ocho: 8, eight: 8, nueve: 9, nine: 9, diez: 10, ten: 10
    };

    function numberBefore(text, unit) {
        var m = text.match(new RegExp('(?:^| )([a-z]+|\\d+) (?:' + unit + ')'));
        if (!m) return null;
        return /^\d+$/.test(m[1]) ? Number(m[1]) : NUMBERS[m[1]] || null;
    }

    // "2 noches con guia para 4 personas" -> package, nights and people, or null
    function parsePlan(text, data) {
        var t = words(text).join(' ');
        var nights = numberBefore(t, 'noche|night|nuit|nacht|notte|notti|noite|ubernacht');
        var people = numberBefore(t, 'person|people|adult|pessoa|amigo|friend');
        if (!people) {
            var somos = t.match(/(?:^| )(?:somos|we are|nous sommes|wir sind|siamo) (\d+|[a-z]+)/);
            if (somos) people = /^\d+$/.test(somos[1]) ? Number(somos[1]) : NUMBERS[somos[1]] || null;
        }
        var guide = /(^| )(guia|guide|guiad|guida|guided|reisefuhrer|fuhrer|fuhrung)/.test(t) &&
            !/(^| )(sin|without|sans|ohne|senza|sem|no) (el |la |a |the |un )?(guia|guide|guida|fuhr)/.test(t);
        if (nights ? nights > data.maxNights : !(guide && people)) return null;
        if (people && people > 100) return null;
        return { id: nights ? (guide ? 'stay_guide' : 'stay') : 'guide', nights: nights || 0, people: people || 1 };
    }

    function buildMessage(d, data) {
        var lines = ['Hola San Cipriano 🌿', ''];
        var p = data.packages[d.package];
        lines.push('🎯 Paquete: ' + (p ? p.es : 'Ya tengo una reserva'));
        lines.push('👥 Personas: ' + d.people);
        lines.push('🌙 Noches: ' + (d.nights === 0 ? '0 (pasadía)' : d.nights));
        if (d.date) lines.push('📅 Llegada: ' + d.date);
        lines.push('👤 Reserva a nombre de: ' + d.name.trim());
        lines.push('📱 Teléfono: ' + d.phone.trim());
        if (p) {
            var q = quote(d.package, d.nights, d.people, data);
            lines.push('💰 Total: ' + cop(q.total));
            lines.push(d.pay === 'nequi'
                ? '✅ Anticipo: ' + cop(q.deposit) + ' al Nequi ' + data.nequi
                : '✅ Anticipo: ' + cop(q.deposit + data.paypalFee) + ' por PayPal ' +
                    (d.pay === 'link' ? '' : 'a ' + data.paypal + ' ') + '(incluye ' + cop(data.paypalFee) + ' de sobrecosto)');
            lines.push('🏁 Saldo al llegar: ' + cop(q.balance));
            lines.push(d.pay === 'link' ? '🔗 Por favor envíenme el link de pago de PayPal.'
                : '📎 Envío el comprobante del anticipo en este chat.');
        }
        lines.push('❓ Pregunta: ' + d.question.trim());
        return lines.join('\n');
    }

    if (typeof module !== 'undefined') {
        module.exports = { isConcrete: isConcrete, findTopic: findTopic, buildMessage: buildMessage,
            parsePlan: parsePlan, quote: quote };
        return;
    }

    // Already answered by a calculated price
    var PRICE_TOPICS = ['stay', 'guide', 'prices', 'included', 'book', 'deposit', 'day_trip'];
    var $ = function (id) { return document.getElementById(id); };
    var data = JSON.parse($('assistant-data').textContent);
    var panel = $('assistant'), toggle = $('assistant-toggle'), chat = $('assistant-chat'), form = $('assistant-form');
    var log = $('assistant-log'), input = $('assistant-input'), question = $('wa-question');
    var pack = $('wa-package'), nightsField = $('wa-nights');
    var lastAsked = '', opener = null;

    function open(view, from) {
        if (panel.hidden) opener = from || toggle;
        panel.hidden = false;
        toggle.style.display = 'none';
        toggle.setAttribute('aria-expanded', 'true');
        chat.hidden = view !== 'chat';
        form.hidden = view !== 'form';
        (view === 'chat' ? input : pack.value ? $('wa-people') : pack).focus();
    }

    function close() {
        panel.hidden = true;
        toggle.style.display = '';
        toggle.setAttribute('aria-expanded', 'false');
        if (opener) opener.focus();
    }

    function bubble(text, mine) {
        var p = document.createElement('p');
        p.className = mine ? 'bg-selva-700 text-white rounded-xl p-3 ml-8' : 'bg-selva-50 text-gray-700 rounded-xl p-3';
        p.textContent = text;
        log.appendChild(p);
        return p;
    }

    function quoteText(id, nights, people, paypal) {
        var q = quote(id, nights, people, data), t = data.text;
        return data.packages[id].name + '\n' + t.people + ': ' + people + ' · ' + t.nights + ': ' + nights +
            '\n' + t.total + ': ' + cop(q.total) + '\n' + t.deposit + ': ' + cop(q.deposit + (paypal ? data.paypalFee : 0)) +
            (paypal ? ' (' + t.withFee + ')' : '') +
            '\n' + t.balance + ': ' + cop(q.balance);
    }

    function answer(asked, topic, planned) {
        var first = bubble(asked, true);
        if (planned) {
            var priced = bubble(quoteText(planned.id, planned.nights, planned.people) + '\n\nNequi: ' + data.nequi +
                '\nPayPal (+' + cop(data.paypalFee) + '): ' + data.paypal + '\n' + data.text.apart, false);
            priced.style.whiteSpace = 'pre-line';
            var book = document.createElement('button');
            book.type = 'button';
            book.className = 'block mt-2 font-semibold underline text-selva-700';
            book.textContent = data.text.bookThis + ' →';
            book.addEventListener('click', function () {
                pack.value = planned.id;
                nightsField.value = String(planned.nights);
                $('wa-people').value = planned.people;
                packageChanged();
                open('form');
            });
            priced.appendChild(book);
            if (!topic || PRICE_TOPICS.indexOf(topic.id) > -1) topic = null;
        }
        if (planned && !topic) {
            log.appendChild($('assistant-topics'));
            log.scrollTop = first.offsetTop - log.offsetTop;
            return;
        }
        var reply = bubble(topic ? topic.a : data.text.noMatch, false);
        if (topic) {
            var link = document.createElement('a');
            link.href = topic.url;
            link.className = 'block mt-2 font-semibold underline text-selva-700';
            link.textContent = data.text.more + ' →';
            reply.appendChild(link);
        }
        log.appendChild($('assistant-topics')); // keep the topics under the latest answer
        log.scrollTop = first.offsetTop - log.offsetTop;
    }

    data.topics.forEach(function (topic) {
        if (!topic.quick) return;
        var b = document.createElement('button');
        b.type = 'button';
        b.className = 'text-left px-3 py-2 rounded-xl border border-selva-300 text-selva-700 font-medium';
        b.textContent = topic.q;
        b.addEventListener('click', function () { answer(topic.q, topic); });
        $('assistant-topics').appendChild(b);
    });

    toggle.addEventListener('click', function () { open('chat'); });
    $('assistant-close').addEventListener('click', close);
    $('assistant-back').addEventListener('click', function () { open('chat'); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !panel.hidden) close(); });

    $('assistant-ask').addEventListener('submit', function (e) {
        e.preventDefault();
        var text = input.value.trim();
        if (!text) return;
        lastAsked = text;
        input.value = '';
        var planned = parsePlan(text, data);
        // With a plan, look for a second question in the message ("2 noches, puedo llevar mi perro?")
        var topics = planned ? data.topics.filter(function (t) { return PRICE_TOPICS.indexOf(t.id) === -1; }) : data.topics;
        answer(text, findTopic(text, topics), planned);
    });

    // Every WhatsApp button on the site
    document.addEventListener('click', function (e) {
        var el = e.target.closest('[data-wa-open]');
        if (!el) return;
        e.preventDefault();
        var wanted = el.getAttribute('data-wa-plan');
        if (wanted) pack.value = wanted;
        packageChanged();
        // From the calculator: people and nights are already chosen
        if (el.getAttribute('data-wa-people')) $('wa-people').value = el.getAttribute('data-wa-people');
        if (el.getAttribute('data-wa-nights')) nightsField.value = el.getAttribute('data-wa-nights');
        showQuote();
        if (!question.value && lastAsked) question.value = lastAsked;
        open('form', el);
    });

    // Buttons that send visitors to the assistant instead of WhatsApp
    document.addEventListener('click', function (e) {
        var el = e.target.closest('[data-ask-open]');
        if (!el) return;
        e.preventDefault();
        open('chat', el);
    });

    // Answers the question while it is being written. Availability is left out: only the community knows it.
    function showKnown() {
        var known = question.value === data.text.bookRequest ? null : findTopic(question.value, data.topics);
        if (known && (known.id === 'advance' || known.id === 'book')) known = null;
        $('wa-known').hidden = !known;
        $('wa-known-text').textContent = known ? known.a : '';
    }
    question.addEventListener('input', showKnown);

    // Shows only what the chosen package needs, and what has to be paid.
    function packageChanged() {
        var p = data.packages[pack.value];
        $('wa-daytrip').hidden = pack.value !== 'day_trip';
        $('wa-fields').hidden = pack.value === 'day_trip';
        Array.prototype.forEach.call(nightsField.options, function (o) {
            if (o.value === '') return;
            o.disabled = o.hidden = !!p && (p.sleeps ? o.value === '0' : o.value !== '0');
        });
        if (p && !p.sleeps) nightsField.value = '0';
        else if (nightsField.value === '0') nightsField.value = '';
        if (p && !question.value) question.value = data.text.bookRequest;
        else if (!p && question.value === data.text.bookRequest) question.value = '';
        showKnown();
        showQuote();
    }

    function peopleCount() {
        var n = Number($('wa-people').value);
        return Number.isInteger(n) && n >= 1 && n <= 100 ? n : 0;
    }

    function showQuote() {
        var ready = data.packages[pack.value] && peopleCount() && nightsField.value !== '';
        $('wa-quote').hidden = !ready;
        if (ready) $('wa-quote-text').textContent = quoteText(pack.value, Number(nightsField.value), peopleCount(),
            $('wa-pay').value !== 'nequi');
    }

    var now = new Date();
    var today = new Date(now - now.getTimezoneOffset() * 60000).toISOString().slice(0, 10);
    $('wa-date').min = today;
    // An error disappears as soon as its field is edited
    form.addEventListener('input', function (e) {
        var err = $(e.target.id + '-err');
        if (err) { err.textContent = ''; e.target.removeAttribute('aria-invalid'); }
    });
    pack.addEventListener('change', packageChanged);
    nightsField.addEventListener('change', showQuote);
    $('wa-pay').addEventListener('change', showQuote);
    $('wa-people').addEventListener('input', showQuote);

    function check(field, ok, message) {
        $(field + '-err').textContent = ok ? '' : message;
        $(field).setAttribute('aria-invalid', String(!ok));
        return ok;
    }

    form.addEventListener('submit', function (e) {
        e.preventDefault();
        if (pack.value === 'day_trip') return;
        var date = $('wa-date').value, t = data.text;
        var phone = $('wa-phone').value.replace(/[\s\-()]/g, '');
        var checks = [
            ['wa-package', pack.value !== '', t.errPackage],
            ['wa-people', peopleCount() > 0, t.errPeople],
            ['wa-nights', nightsField.value !== '', t.errNights],
            ['wa-date', date !== '' && (date >= today || pack.value === 'booked'), t.errDate],
            ['wa-name', /\p{L}{2,}/u.test($('wa-name').value), t.errName],
            ['wa-phone', /^\+?\d{10,15}$/.test(phone), t.errPhone],
            ['wa-question', isConcrete(question.value, data), t.errQuestion]
        ];
        var failed = checks.filter(function (c) { return !check(c[0], c[1], c[2]); });
        if (failed.length) {
            $(failed[0][0]).focus();
            return;
        }
        var message = buildMessage({
            package: pack.value, people: peopleCount(), nights: Number(nightsField.value), date: date,
            name: $('wa-name').value, phone: $('wa-phone').value, pay: $('wa-pay').value,
            question: question.value
        }, data);
        window.open('https://wa.me/' + data.number + '?text=' + encodeURIComponent(message), '_blank', 'noopener');
    });
    packageChanged();
})();
