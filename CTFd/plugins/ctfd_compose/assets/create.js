CTFd.plugin.run((_CTFd) => {
    const $ = _CTFd.lib.$;

    // Load available challenge directories
    CTFd.fetch('/api/v1/plugins/ctfd_compose/admin/challenges-dirs', {
        method: 'GET',
    })
    .then(r => r.json())
    .then(res => {
        if (res.success && res.data && res.data.length > 0) {
            const select = $('#compose_dir_select');
            select.empty().append($('<option>', {
                value: '',
                text: '-- Choose directory --'
            }));

            const groups = {};
            const itemsByPath = {};

            res.data.forEach(item => {
                const d = typeof item === 'string' ? {
                    path: item,
                    name: item.includes('/') ? item.split('/').pop() : item,
                    category: item.includes('/') ? item.split('/')[0] : 'General',
                    service_port: 80,
                    redirect_type: 'http',
                    dynamic_flag: false
                } : item;

                const cat = d.category || 'General';
                if (!groups[cat]) {
                    groups[cat] = [];
                }
                groups[cat].push(d);
                itemsByPath[d.path] = d;
            });

            // Populate <optgroup> elements
            Object.keys(groups).sort().forEach(cat => {
                const optgroup = $('<optgroup>', { label: `── ${cat.toUpperCase()} ──` });
                groups[cat].forEach(d => {
                    optgroup.append($('<option>', {
                        value: d.path,
                        text: d.name
                    }));
                });
                select.append(optgroup);
            });

            select.on('change', function() {
                const val = $(this).val();
                if (val && itemsByPath[val]) {
                    const item = itemsByPath[val];
                    $('#compose_dir').val(item.path);

                    if (item.service_port) {
                        $('#service_port').val(item.service_port);
                    }

                    if (item.redirect_type) {
                        $('#redirect_type').val(item.redirect_type);
                    }

                    if (item.dynamic_flag !== undefined) {
                        $('#dynamic_flag').prop('checked', item.dynamic_flag).trigger('change');
                    }

                    // Auto-fill Category in CTFd create form if empty
                    const catInput = $('input[name="category"]');
                    if (catInput.length && (!catInput.val() || catInput.val().trim() === '')) {
                        catInput.val(item.category.toUpperCase());
                    }

                    // Auto-suggest Challenge Name if empty
                    const nameInput = $('input[name="name"]');
                    if (nameInput.length && (!nameInput.val() || nameInput.val().trim() === '')) {
                        let clean = item.name.replace(/^challenge-\d+-/i, '').replace(/[-_]/g, ' ');
                        clean = clean.split(' ').map(w => w.charAt(0).toUpperCase() + w.slice(1)).join(' ');
                        nameInput.val(clean);
                    }
                }
            });
        }
    })
    .catch(err => console.log('Could not load challenge directories', err));

    $('#dynamic_flag').on('change', function() {
        if ($(this).is(':checked')) {
            $('#flag_template_group').show();
        } else {
            $('#flag_template_group').hide();
        }
    });
});
