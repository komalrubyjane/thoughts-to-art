function generateArt() {
  const thought = document.getElementById("thought").value;
  if (!thought.trim()) return alert("Write something");

  // MAIN UI IMAGE (DO NOT TOUCH)
  const overlay = document.getElementById("overlay");
  const progress = document.getElementById("progressText");
  const overlayImg = document.getElementById("overlayImage");
  const spinner = document.getElementById("spinner");
  const actions = document.getElementById("overlayActions");
  const downloadBtn = document.getElementById("downloadOverlay");
  const closeBtn = document.getElementById("closeOverlay");

  // Reset overlay state
  overlay.classList.remove("hidden");
  spinner.classList.remove("hidden");
  overlayImg.classList.add("hidden");
  actions.classList.add("hidden");
  progress.innerText = "Generating…";

  const es = new EventSource(
    `http://127.0.0.1:5000/generate?thought=${encodeURIComponent(thought)}`
  );

  es.onmessage = (e) => {
    if (e.data.startsWith("progress:")) {
      const [, percent, eta] = e.data.split(":");

      progress.innerText =
        eta === "calculating"
          ? `Generating… ${percent}%\nCalculating time…`
          : `Generating… ${percent}%\n⏳ ~${eta}s remaining`;
    }

    if (e.data.startsWith("done:")) {
      const [, base64, total] = e.data.split(":");

      // Show image INSIDE OVERLAY
      overlayImg.src = "data:image/png;base64," + base64;
      overlayImg.classList.remove("hidden");

      spinner.classList.add("hidden");
      actions.classList.remove("hidden");

      progress.innerText = `Completed ✓\n⏳ Took ${total}s`;

      // Download
      downloadBtn.onclick = () => {
        const a = document.createElement("a");
        a.href = overlayImg.src;
        a.download = "mindcanvas.png";
        a.click();
      };

      // Close overlay
      closeBtn.onclick = () => {
        overlay.classList.add("hidden");
        overlayImg.classList.add("hidden");
        actions.classList.add("hidden");
        progress.innerText = "";
      };

      es.close();
    }
  };
}
