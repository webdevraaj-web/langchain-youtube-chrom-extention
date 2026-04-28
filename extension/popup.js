let currentVideoId = null;
async function getVideoDetails() {
  const [tab] = await chrome.tabs.query({
    active: true,
    currentWindow: true
  });

  const url = new URL(tab.url);
  const videoId = url.searchParams.get("v");
  const prompt=document.getElementById("prompt")

  if (!videoId) return null;

 
  document.getElementById("thumbnail").src =
    `https://img.youtube.com/vi/${videoId}/hqdefault.jpg`;

 
  try {
    const result = await chrome.scripting.executeScript({
      target: { tabId: tab.id },
      func: () => document.title
    });

    document.getElementById("title").innerText =
      result[0].result.replace(" - YouTube", "");
  } catch {
    document.getElementById("title").innerText = "YouTube Video";
  }

  return videoId;
}

 
document.addEventListener("DOMContentLoaded", async () => {
  currentVideoId = await getVideoDetails();

  if (!currentVideoId) return;

 
  const saved = localStorage.getItem(currentVideoId);
  if (saved) {
    document.getElementById("output").innerText = saved;
  }
});

 
async function generateSummary() {
  if (!currentVideoId) return;

  const prompt = document.getElementById("prompt").value;

  document.getElementById("output").innerText = "Loading...";

  try {
    const res = await fetch(
      `http://localhost:8000/summarize?video_id=${currentVideoId}&query=${encodeURIComponent(prompt)}`
    );

    const data = await res.json();

    document.getElementById("output").innerText = data.summary;

    localStorage.setItem(currentVideoId, data.summary);

  } catch {
    document.getElementById("output").innerText = "Error fetching summary";
  }
}

 

document.getElementById("summarize").onclick = generateSummary;


document.getElementById("clear").onclick = () => {
  if (!currentVideoId) return;

  localStorage.removeItem(currentVideoId);
  document.getElementById("output").innerText = "";
};