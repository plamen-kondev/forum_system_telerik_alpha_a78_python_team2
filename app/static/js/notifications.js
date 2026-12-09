// Notification bell: asks for the unread count every 15 seconds
// and loads the latest notifications when the menu opens.
(function () {
    const menu = document.getElementById("notifMenu");
    if (!menu) return;   // the bell only exists for logged-in users

    const countBadge = document.getElementById("notifCount");
    const list = document.getElementById("notifList");
    const markAllButton = document.getElementById("notifMarkAll");
    const POLL_EVERY_MS = 15000;
    let timer = null;

    function showCount(count) {
        countBadge.textContent = count > 9 ? "9+" : String(count);
        countBadge.hidden = count === 0;   // no badge when everything is read
    }

    async function refreshCount() {
        // A hidden tab doesn't need updates; we refresh as soon as it is visible again
        if (document.visibilityState !== "visible") return;
        try {
            const response = await fetch("/api/notifications/unread-count");
            if (response.status === 401) {   // logged out (e.g. in another tab): stop asking
                clearInterval(timer);
                return;
            }
            if (!response.ok) return;
            const data = await response.json();
            showCount(data.count);
        } catch (error) {
            // Network hiccup: just try again on the next tick
        }
    }

    function timeAgo(seconds) {
        // seconds_ago comes from the server, so the visitor's time zone doesn't matter
        if (seconds < 60) return "just now";
        const minutes = Math.floor(seconds / 60);
        if (minutes < 60) return minutes + " min ago";
        const hours = Math.floor(minutes / 60);
        if (hours < 24) return hours + " h ago";
        return Math.floor(hours / 24) + " d ago";
    }

    function renderList(notifications) {
        list.replaceChildren();   // remove the old items

        if (notifications.length === 0) {
            const empty = document.createElement("p");
            empty.className = "notif-empty";
            empty.textContent = "No notifications yet.";
            list.append(empty);
            return;
        }

        for (const notification of notifications) {
            const item = document.createElement("a");
            item.className = notification.is_read ? "notif-item" : "notif-item is-unread";
            item.href = "/notifications/" + notification.id;

            // textContent, never innerHTML: topic titles are written by users
            // and must show up as plain text, not run as HTML
            const text = document.createElement("span");
            text.className = "notif-text";
            text.textContent = notification.message;

            const time = document.createElement("span");
            time.className = "notif-time";
            time.textContent = timeAgo(notification.seconds_ago);

            item.append(text, time);
            list.append(item);
        }
    }

    async function loadList() {
        try {
            const response = await fetch("/api/notifications");
            if (!response.ok) return;
            renderList(await response.json());
        } catch (error) {
            // Leave the old list in place
        }
    }

    // Bootstrap fires this event just before the dropdown opens
    menu.addEventListener("show.bs.dropdown", loadList);

    markAllButton.addEventListener("click", async function () {
        await fetch("/api/notifications/read-all", { method: "POST" });
        showCount(0);
        loadList();
    });

    // Coming back to the tab: update right away instead of waiting up to 15 s
    document.addEventListener("visibilitychange", refreshCount);

    refreshCount();
    timer = setInterval(refreshCount, POLL_EVERY_MS);
})();