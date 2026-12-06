(() => {
    CTFd._internal.challenge.data = undefined;
    CTFd._internal.challenge.renderer = null;
    CTFd._internal.challenge.preRender = function () {};
    CTFd._internal.challenge.render = null;

    if (window._composeTimerInterval) {
        clearInterval(window._composeTimerInterval);
        window._composeTimerInterval = null;
    }

    const $ = (window.$ !== undefined) ? window.$ : (CTFd.lib && CTFd.lib.$ ? CTFd.lib.$ : null);

    function formatTime(seconds) {
        const mins = Math.floor(seconds / 60);
        const secs = seconds % 60;
        return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
    }

    function showAlert(title, html) {
        if (CTFd._functions && CTFd._functions.events && CTFd._functions.events.eventAlert) {
            CTFd._functions.events.eventAlert({ title: title, html: html, button: "OK" });
        } else {
            alert(`${title}: ${html}`);
        }
    }

    function loadContainerInfo() {
        if (!CTFd._internal.challenge.data || !CTFd._internal.challenge.data.id) return;
        const challengeId = CTFd._internal.challenge.data.id;
        const isSolved = Boolean(CTFd._internal.challenge.data.solved_by_me);

        if (window._composeTimerInterval) {
            clearInterval(window._composeTimerInterval);
            window._composeTimerInterval = null;
        }

        if (isSolved) {
            if ($) {
                $('#compose-loading').hide();
                $('#compose-stopped').hide();
                $('#compose-running').hide();
                $('#compose-solved').show();
                $('#compose-badge').removeClass('bg-secondary bg-danger bg-light text-dark').addClass('bg-success text-white').text('Solved');
            }
            return;
        }

        const url = `/api/v1/plugins/ctfd_compose/container?challenge_id=${challengeId}`;

        if ($) {
            $('#compose-loading').show();
            $('#compose-stopped').hide();
            $('#compose-running').hide();
            $('#compose-solved').hide();
        }

        CTFd.fetch(url, {
            method: 'GET',
            headers: { 'Accept': 'application/json', 'Content-Type': 'application/json' }
        })
        .then(r => r.json())
        .then(res => {
            if ($) $('#compose-loading').hide();
            if (window._composeTimerInterval) {
                clearInterval(window._composeTimerInterval);
                window._composeTimerInterval = null;
            }

            if (res.success && res.data && res.data.status === 'solved') {
                if ($) {
                    $('#compose-badge').removeClass('bg-secondary bg-danger bg-light text-dark').addClass('bg-success text-white').text('Solved');
                    $('#compose-running').hide();
                    $('#compose-stopped').hide();
                    $('#compose-solved').show();
                }
            } else if (res.success && res.data && res.data.status === 'running') {
                const data = res.data;
                if ($) {
                    $('#compose-badge').removeClass('bg-secondary bg-danger bg-light text-dark').addClass('bg-success text-white').text('Running');
                    $('#compose-connection-input').val(data.connection);
                    $('#compose-created-by').text(data.created_by || '--');
                    $('#compose-owner-line').toggle(Boolean(data.shared));
                    if (data.max_containers !== undefined) {
                        $('#compose-usage').text(`Team containers: ${data.team_active}/${data.max_containers}`);
                    }

                    if (data.redirect_type === 'http') {
                        $('#compose-link-open').attr('href', data.connection).show();
                    } else {
                        $('#compose-link-open').hide();
                    }

                    $('#compose-renews-left').text(data.renews_left);
                    if (data.renews_left <= 0) {
                        $('#compose-btn-renew').prop('disabled', true);
                    } else {
                        $('#compose-btn-renew').prop('disabled', false);
                    }

                    let remaining = data.remaining_time;
                    $('#compose-timer').text(formatTime(remaining));

                    window._composeTimerInterval = setInterval(() => {
                        remaining -= 1;
                        if (remaining <= 0) {
                            clearInterval(window._composeTimerInterval);
                            window._composeTimerInterval = null;
                            loadContainerInfo();
                        } else {
                            $('#compose-timer').text(formatTime(remaining));
                        }
                    }, 1000);

                    $('#compose-solved').hide();
                    $('#compose-stopped').hide();
                    $('#compose-running').show();
                }
            } else {
                if ($) {
                    $('#compose-badge').removeClass('bg-success text-white').addClass('bg-secondary text-white').text('Stopped');
                    if (res.data && res.data.max_containers !== undefined) {
                        $('#compose-usage').text(`Team containers: ${res.data.team_active}/${res.data.max_containers}`);
                    }
                    $('#compose-running').hide();
                    $('#compose-solved').hide();
                    $('#compose-stopped').show();
                }
            }
        })
        .catch(err => {
            if ($) {
                $('#compose-loading').hide();
                $('#compose-stopped').show();
            }
            console.error("Error fetching container info:", err);
        });
    }

    CTFd._internal.challenge.postRender = function () {
        setTimeout(loadContainerInfo, 50);
    };

    CTFd._internal.challenge.startContainer = function () {
        if (!CTFd._internal.challenge.data || !CTFd._internal.challenge.data.id) return;
        if (CTFd._internal.challenge.data.solved_by_me) {
            showAlert("Notice", "You have already solved this challenge!");
            return;
        }

        const challengeId = CTFd._internal.challenge.data.id;
        const url = `/api/v1/plugins/ctfd_compose/container`;

        if ($) {
            $('#compose-stopped').hide();
            $('#compose-loading-text').text("Deploying container via docker compose...");
            $('#compose-loading').show();
        }

        CTFd.fetch(url, {
            method: 'POST',
            headers: { 'Accept': 'application/json', 'Content-Type': 'application/json' },
            body: JSON.stringify({ challenge_id: challengeId })
        })
        .then(r => r.json())
        .then(res => {
            if ($) $('#compose-loading').hide();
            if (res.success) {
                loadContainerInfo();
                showAlert("Success", "Your team container has been deployed!");
            } else {
                showAlert("Error", res.message || "Failed to launch container");
                loadContainerInfo();
            }
        })
        .catch(err => {
            if ($) $('#compose-loading').hide();
            showAlert("Error", "Network or server error while starting container.");
            loadContainerInfo();
        });
    };

    CTFd._internal.challenge.renewContainer = function () {
        if (!CTFd._internal.challenge.data || !CTFd._internal.challenge.data.id) return;
        const challengeId = CTFd._internal.challenge.data.id;
        const url = `/api/v1/plugins/ctfd_compose/container`;

        if ($) $('#compose-btn-renew').prop('disabled', true).text("Renewing...");

        CTFd.fetch(url, {
            method: 'PATCH',
            headers: { 'Accept': 'application/json', 'Content-Type': 'application/json' },
            body: JSON.stringify({ challenge_id: challengeId })
        })
        .then(r => r.json())
        .then(res => {
            if ($) $('#compose-btn-renew').prop('disabled', false);
            if (res.success) {
                loadContainerInfo();
                showAlert("Success", res.message || "Container duration extended!");
            } else {
                showAlert("Error", res.message || "Failed to renew container.");
                loadContainerInfo();
            }
        })
        .catch(err => {
            if ($) $('#compose-btn-renew').prop('disabled', false);
            showAlert("Error", "Network error while renewing container.");
        });
    };

    CTFd._internal.challenge.destroyContainer = function () {
        if (!CTFd._internal.challenge.data || !CTFd._internal.challenge.data.id) return;
        if (!confirm("Stop and destroy this container? All team members will lose access.")) return;

        const challengeId = CTFd._internal.challenge.data.id;
        const url = `/api/v1/plugins/ctfd_compose/container`;

        if ($) {
            $('#compose-running').hide();
            $('#compose-loading-text').text("Stopping container...");
            $('#compose-loading').show();
        }

        CTFd.fetch(url, {
            method: 'DELETE',
            headers: { 'Accept': 'application/json', 'Content-Type': 'application/json' },
            body: JSON.stringify({ challenge_id: challengeId })
        })
        .then(r => r.json())
        .then(res => {
            if ($) $('#compose-loading').hide();
            if (res.success) {
                loadContainerInfo();
                showAlert("Success", "Team container has been destroyed.");
            } else {
                showAlert("Error", res.message || "Failed to stop container.");
                loadContainerInfo();
            }
        })
        .catch(err => {
            if ($) $('#compose-loading').hide();
            showAlert("Error", "Network error while stopping container.");
            loadContainerInfo();
        });
    };

    CTFd._internal.challenge.copyConn = function () {
        const input = document.getElementById("compose-connection-input");
        if (!input) return;
        input.select();
        input.setSelectionRange(0, 99999);
        navigator.clipboard.writeText(input.value).then(() => {
            const btn = document.getElementById("compose-btn-copy");
            if (btn) {
                const original = btn.innerHTML;
                btn.innerHTML = `<i class="fas fa-check text-success"></i>`;
                setTimeout(() => { btn.innerHTML = original; }, 1500);
            }
        });
    };

    CTFd._internal.challenge.submit = function (preview) {
        const challengeId = CTFd._internal.challenge.data.id;
        const submission = $('#challenge-input').val();

        const body = {
            'challenge_id': challengeId,
            'submission': submission,
        };
        const params = {};
        if (preview) params['preview'] = true;

        return CTFd.api.post_challenge_attempt(params, body).then(function (response) {
            return response;
        });
    };
})();
