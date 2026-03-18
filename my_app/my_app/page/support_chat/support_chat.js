// frappe.pages['support-chat'].on_page_load = function(wrapper) {
// 	var page = frappe.ui.make_app_page({
// 		parent: wrapper,
// 		title: 'Support Chat',
// 		single_column: true
// 	});
// }
frappe.pages['support-chat'].on_page_load = function(wrapper) {

    // ✅ Create unique chat session ID when page loads
    let chat_session_id = "SESSION-" + Date.now();

    let page = frappe.ui.make_app_page({
        parent: wrapper,
        title: 'AI Support Assistant',
        single_column: true
    });

    $(page.body).html(`
        <div class="chat-container">
            <div id="chat-log" style="border:1px solid #d1d8dd; height:300px; overflow-y:auto; padding:10px; margin-bottom:10px;">
                <div><b>Assistant:</b> Hi! I can help you with flight and ticket questions. Try asking "flights from BLR to BOM" or "status of ticket &lt;ticket-name&gt;".</div>
            </div>
            <div class="input-group">
                <input type="text" id="chat-input" class="form-control" placeholder="Type your question here...">
                <span class="input-group-btn">
                    <button class="btn btn-primary" id="chat-send">Send</button>
                </span>
            </div>
        </div>
    `);

    const $log = $('#chat-log');
    const $input = $('#chat-input');

    // 🔗 Convert plain URLs to clickable links
    function linkify(text) {
        const urlRegex = /(https?:\/\/[^\s]+)/g;
        return text.replace(urlRegex, function(url) {
            return `<a href="${url}" target="_blank">${url}</a>`;
        });
    }

    function add_message(sender, text) {
        // escape HTML first
        let safe = $('<div>').text(text || '').html();
        // restore line breaks
        safe = safe.replace(/\n/g, '<br>');
        // then convert URLs to <a> tags
        safe = linkify(safe);

        $log.append(`<div><b>${sender}:</b> ${safe}</div>`);
        $log.scrollTop($log[0].scrollHeight);
    }

    function send_message() {
        let msg = $input.val().trim();
        if (!msg) return;

        add_message('You', msg);
        $input.val('');

        frappe.call({
            method: 'my_app.my_app.doctype.airplane_ticket.airplane_ticket.ai_support_reply',
            args: { 
                message: msg,
                session_id: chat_session_id   // ✅ Send session ID to backend
            },
            callback: function(r) {
                if (r.message) {
                    add_message('Assistant', r.message);
                } else {
                    add_message('Assistant', 'Sorry, something went wrong.');
                }
            },
            error: function() {
                add_message('Assistant', 'Sorry, there was a server error.');
            }
        });
    }

    $('#chat-send').on('click', send_message);

    $input.on('keypress', function(e) {
        if (e.which === 13) { // Enter key
            send_message();
        }
    });
};
