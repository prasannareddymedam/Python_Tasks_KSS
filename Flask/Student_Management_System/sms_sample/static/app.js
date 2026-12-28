const api = document.body.dataset.api;
const $ = id => document.getElementById(id);
const loading = on => $('loader').classList.toggle('show', on);

// Small popup message
function toast(text) {
    $('toast').textContent = text;
    $('toast').classList.add('show');
    setTimeout(() => $('toast').classList.remove('show'), 2500);
}

// One function for all API calls, with the spinner
async function call(path = '', method = 'GET', body) {
    loading(true);
    try {
        const response = await fetch(api + path, {
            method, headers: { 'Content-Type': 'application/json' }, body: body && JSON.stringify(body)
        });
        if (!response.ok) throw new Error('Request failed. Check the values.');
        return await response.json();
    } catch (error) {
        toast(error instanceof TypeError ? 'Cannot connect. Is server.py running?' : error.message);
        return null;
    } finally {
        loading(false);
    }
}

async function getStudents() {
    const result = await call();
    return result ? result.data || result : [];  // MySQL sends data, list version sends an array
}

// Framer Motion style animation
function reveal(selector) {
    const items = document.querySelectorAll(selector);
    if (window.Motion && items.length) {
        Motion.animate(items, { opacity: [0, 1], y: [25, 0] }, { delay: Motion.stagger(0.08), duration: 0.45 });
    }
}

// Adds an element with safe text (no HTML injection)
function make(parent, tag, text = '') {
    const element = document.createElement(tag);
    element.textContent = text;
    parent.appendChild(element);
    return element;
}

const countBy = (list, key) => list.reduce((map, s) => map.set(s[key], (map.get(s[key]) || 0) + 1), new Map());

async function dashboard() {
    const list = await getStudents();
    $('total').textContent = list.length;
    $('courses').textContent = countBy(list, 'course').size;
    $('departments').textContent = countBy(list, 'department').size;
    $('age').textContent = list.length ? Math.round(list.reduce((sum, s) => sum + s.age, 0) / list.length) : 0;
    list.slice(-5).reverse().forEach(s => make($('recent'), 'li', `${s.name} · ${s.course}`));
    if (!list.length) make($('recent'), 'li', 'No students yet. Use the Add tab.');
}

async function studentsPage() {
    let list = await getStudents();
    let shown = [];
    const columns = ['id', 'name', 'course', 'department', 'gender', 'age'];
    $('search').value = new URLSearchParams(location.search).get('q') || '';
    function draw() {
        const text = $('search').value.toLowerCase();
        const gender = $('gender').value;
        shown = list.filter(s => (!gender || s.gender === gender) &&
            columns.slice(0, 4).some(k => String(s[k]).toLowerCase().includes(text)));
        const by = $('sort').value || 'id';
        shown.sort((a, b) => String(a[by]).localeCompare(String(b[by]), undefined, { numeric: true }));
        $('rows').innerHTML = '';
        shown.forEach(s => {
            const row = make($('rows'), 'tr');
            columns.forEach(k => make(row, 'td', s[k]).dataset.label = k);
            const actions = make(row, 'td');
            const view = make(actions, 'button', 'View');
            view.onclick = () => {
                $('details').innerHTML = '';
                make($('details'), 'h2', s.name);
                columns.forEach(k => make($('details'), 'p', `${k.toUpperCase()}: ${s[k]}`));
                $('profile').showModal();
            };
            const edit = make(actions, 'button');
            edit.innerHTML = '<svg viewBox="0 0 24 24"><path d="M4 20h4L19 9l-4-4L4 16zM13 7l4 4"/></svg>';
            edit.title = 'Edit';
            edit.onclick = () => location.href = `/add?id=${s.id}`;
            const remove = make(actions, 'button');
            remove.innerHTML = '<svg viewBox="0 0 24 24"><path d="M3 6h18M8 6V3h8v3M6 6l1 15h10l1-15"/></svg>';
            remove.title = 'Delete';
            remove.onclick = async () => {
                if (!confirm(`Delete ${s.name}?`)) return;
                const result = await call(`/${s.id}`, 'DELETE');
                if (!result) return;
                list = list.filter(x => x.id !== s.id);
                location.reload();
            };
        });
        if (!shown.length) make(make($('rows'), 'tr'), 'td', 'No students found').colSpan = 7;
    }
    $('search').oninput = $('gender').onchange = $('sort').onchange = draw;
    // Download the visible students as a spreadsheet file
    $('export').onclick = () => {
        const clean = v => '"' + String(v).replace(/^[=+\-@]/, "'$&").replace(/"/g, '""') + '"';
        const csv = [columns, ...shown.map(s => columns.map(k => s[k]))].map(r => r.map(clean).join(',')).join('\n');
        const link = document.createElement('a');
        link.href = URL.createObjectURL(new Blob([csv], { type: 'text/csv' }));
        link.download = 'students.csv';
        link.click();
    };
    draw();
    reveal('#rows tr');
}

// Same form for adding and editing
async function formPage() {
    const form = $('studentForm');
    const id = new URLSearchParams(location.search).get('id');
    if (id) {
        $('formTitle').textContent = 'Edit student';
        const student = await call(`/${id}`);
        if (!student) return;
        ['name', 'course', 'department', 'gender', 'age'].forEach(k => form.elements[k].value = student[k]);
    }
    form.onsubmit = async event => {
        event.preventDefault();
        const data = Object.fromEntries(new FormData(form));
        data.age = Number(data.age);
        const result = await call(id ? `/${id}` : '', id ? 'PUT' : 'POST', data);
        if (!result) return;
        toast(result.message);
        if (id) setTimeout(() => location.href = '/dashboard', 900);
        else form.reset();
    };
}

async function departments() {
    const list = await getStudents();
    [['byDepartment', 'department'], ['byCourse', 'course']].forEach(([box, key]) => {
        countBy(list, key).forEach((count, name) => {
            const card = make($(box), 'a');
            card.className = 'card';
            card.href = `/dashboard?q=${encodeURIComponent(name)}`;
            make(card, 'h3', name);
            make(card, 'strong', count);
        });
        if (!list.length) make($(box), 'p', 'No data yet.');
    });
}

reveal('.pop');
if ($('total')) dashboard();
if ($('rows')) studentsPage();
if ($('studentForm')) formPage();
if ($('byDepartment')) departments();

// Spinner while moving to another page
document.querySelectorAll('nav a, a.btn').forEach(a => a.addEventListener('click', () => loading(true)));
window.addEventListener('pageshow', e => e.persisted && loading(false));
