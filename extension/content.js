let currentVideoId = "";

function injectSummarizer() {
    // 1. Abort if not on a video page (vital since manifest targets all of YouTube for SPA reasons)
    if (!window.location.pathname.startsWith('/watch')) {
        const existing = document.getElementById('yt-summarizer-container');
        if (existing) existing.remove();
        return;
    }

    const newVideoId = new URLSearchParams(window.location.search).get('v');
    const existingContainer = document.getElementById('yt-summarizer-container');

    // 2. If already injected, just reset the content back to default if the video changed
    if (existingContainer) {
        if (currentVideoId !== newVideoId) {
            currentVideoId = newVideoId;
            const btn = document.getElementById('yt-summarizer-btn');
            const content = document.getElementById('yt-summarizer-content');
            if (btn && content) {
                btn.disabled = false;
                btn.innerHTML = "Generate";
                content.className = "";
                content.innerHTML = "Click generate to auto-magically summarize this video using the Python backend.";
            }
        }
        return;
    }

    currentVideoId = newVideoId;

    // 'above-the-fold' or 'secondary' column works best for injection on YouTube
    // For standard desktop view, '#secondary-inner' is right above recommendations
    // For theater mode / wide screens, '#related' or '#below' works well
    const target = document.querySelector('#secondary-inner') || document.querySelector('#related');
    
    if (!target) {
        // If YouTube hasn't loaded the layout yet, poll
        setTimeout(injectSummarizer, 1000);
        return;
    }

    const container = document.createElement('div');
    container.id = 'yt-summarizer-container';

    container.innerHTML = `
        <div id="yt-summarizer-header">
            <h2 id="yt-summarizer-title">✨ AI Video Summary</h2>
            <button id="yt-summarizer-btn">Generate</button>
        </div>
        <div id="yt-summarizer-content">Click generate to auto-magically summarize this video using the Python backend.</div>
    `;

    // Prepend to show it at the very top of the right column
    target.prepend(container);

    const btn = document.getElementById('yt-summarizer-btn');
    const content = document.getElementById('yt-summarizer-content');

    btn.addEventListener('click', () => {
        btn.disabled = true;
        btn.innerHTML = `<span class="yt-spinner"></span> Processing...`;
        content.innerHTML = "";
        content.className = "";

        // Pass to background script to bypass HTTPS -> HTTP mixed content policy on YouTube pages
        chrome.runtime.sendMessage({ action: "summarize", url: window.location.href }, (response) => {
            btn.disabled = false;
            btn.innerHTML = "Regenerate";
            
            if (response && response.summary) {
                content.innerHTML = response.summary;
            } else {
                content.className = "yt-summarizer-error";
                content.innerHTML = response?.error || "Unknown error occurred connecting to the backend.";
            }
        });
    });
}

// Call initially
injectSummarizer();

// YouTube is an SPA (Single Page Application). Navigation events don't trigger full DOM reloads.
document.addEventListener('yt-navigate-finish', injectSummarizer);
