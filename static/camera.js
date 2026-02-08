let irisHash = null;
let lastUndoParty = null;
const video = document.getElementById("video");

// Open camera
navigator.mediaDevices.getUserMedia({ video: true })
.then(stream => {
    video.srcObject = stream;
    video.play();
})
.catch(err => alert("Cannot access camera: " + err));

// Scan Eye button
function scanEye() {
    if (video.videoWidth === 0) {
        alert("Camera not ready");
        return;
    }

    const canvas = document.createElement("canvas");
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    const ctx = canvas.getContext("2d");
    ctx.drawImage(video, 0, 0);

    const imageData = canvas.toDataURL("image/png");
    irisHash = simpleHash(imageData);

    document.getElementById("response").innerText =
        "✅ Eye biometric confirmed. You may now vote.";
    document.getElementById("voteBtn").disabled = false;
}

// Simple hash function
function simpleHash(str) {
    let hash = 0;
    for (let i = 0; i < str.length; i++) {
        hash = ((hash << 5) - hash) + str.charCodeAt(i);
        hash |= 0;
    }
    return hash.toString();
}

// Cast Vote button
function castVote() {
    const voterId = document.getElementById("voterId").value;
    const party = document.getElementById("party").value;

    if (!voterId || !irisHash) {
        alert("Please enter voter number and scan eye first!");
        return;
    }

    fetch("/vote", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ voter_id: voterId, party: party, iris_hash: irisHash })
    })
    .then(res => res.json())
    .then(data => {
        document.getElementById("response").innerText =
            JSON.stringify(data, null, 2);
        irisHash = null;
        document.getElementById("voteBtn").disabled = true;
        document.getElementById("voterId").value = '';
    });
}

// Undo vote
function askUndo() {
    fetch("/undo", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ confirm: false })
    })
    .then(res => res.json())
    .then(data => {
        document.getElementById("response").innerText =
            JSON.stringify(data, null, 2);
        if (data.last_vote_party) {
            lastUndoParty = data.last_vote_party;
            document.getElementById("confirmUndoBtn").style.display = "inline";
        } else {
            document.getElementById("confirmUndoBtn").style.display = "none";
        }
    });
}

function confirmUndo() {
    fetch("/undo", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ confirm: true })
    })
    .then(res => res.json())
    .then(data => {
        document.getElementById("response").innerText =
            JSON.stringify(data, null, 2);
        document.getElementById("confirmUndoBtn").style.display = "none";
        lastUndoParty = null;
    });
}