chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
    if (request.action === "summarize") {
        fetch("http://127.0.0.1:5000/summary?url=" + encodeURIComponent(request.url))
            .then(response => response.json())
            .then(data => sendResponse(data))
            .catch(error => {
                console.error("Fetch error:", error);
                sendResponse({error: "Failed to connect to the summarizer server (Make sure app.py is running on port 5000)."});
            });
        
        // Return true to indicate we wish to send a response asynchronously (this keeps the message channel open)
        return true;
    }
});
