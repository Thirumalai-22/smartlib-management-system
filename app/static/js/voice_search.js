/**
 * SmartLib — Voice Search JS
 * Uses Web Speech API for browser-native voice capture
 */
let recognition = null;
let isListening = false;
let currentLang = 'ta-IN';

function setLang(lang, btn) {
  currentLang = lang;
  document.querySelectorAll('.lang-pill').forEach(b => b.classList.remove('active'));
  btn.classList.add('active');
}

function toggleListening() {
  if (isListening) {
    stopListening();
  } else {
    startListening();
  }
}

function startListening() {
  const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SpeechRec) {
    alert('Voice search is not supported in your browser. Please use Chrome or Edge.');
    return;
  }

  recognition = new SpeechRec();
  recognition.lang = currentLang;
  recognition.continuous = false;
  recognition.interimResults = true;
  recognition.maxAlternatives = 1;

  recognition.onstart = () => {
    isListening = true;
    document.getElementById('micBtn').classList.add('listening');
    document.getElementById('micIcon').className = 'fa-solid fa-stop';
    document.getElementById('micStatus').textContent = 'Listening… speak now';
    document.getElementById('waveform').style.display = 'flex';
    document.getElementById('transcriptBox').style.display = 'none';
  };

  recognition.onresult = (event) => {
    const transcript = Array.from(event.results)
      .map(r => r[0].transcript).join('');
    document.getElementById('transcriptText').textContent = transcript;
    document.getElementById('transcriptBox').style.display = 'block';

    if (event.results[0].isFinal) {
      stopListening();
      sendVoiceSearch(transcript);
    }
  };

  recognition.onerror = (event) => {
    console.error('Speech recognition error:', event.error);
    document.getElementById('micStatus').textContent = 'Error: ' + event.error + '. Try again.';
    stopListening();
  };

  recognition.onend = () => { stopListening(); };

  recognition.start();
}

function stopListening() {
  isListening = false;
  if (recognition) { try { recognition.stop(); } catch(e){} }
  document.getElementById('micBtn').classList.remove('listening');
  document.getElementById('micIcon').className = 'fa-solid fa-microphone';
  document.getElementById('micStatus').textContent = 'Click to listen again';
  document.getElementById('waveform').style.display = 'none';
}

function sendVoiceSearch(transcript) {
  const langCode = currentLang.split('-')[0];  // 'ta', 'en', 'hi'
  document.getElementById('micStatus').textContent = 'Searching…';

  $.ajax({
    url: '/api/voice/search',
    method: 'POST',
    contentType: 'application/json',
    data: JSON.stringify({ transcript, language: langCode }),
    success: function(res) {
      if (res.status === 'success') {
        const d = res.data;
        if (d.translated && d.translated !== transcript) {
          document.getElementById('translatedBox').style.display = 'block';
          document.getElementById('translatedText').textContent = d.translated;
        }

        // Auto-redirect removed to allow viewing all search results
        // if (d.results && d.results.length > 0) {
        //   document.getElementById('micStatus').textContent = 'Redirecting...';
        //   window.location.href = `/books/detail/${d.results[0].id}`;
        //   return;
        // }

        renderVoiceResults(d.results);
        document.getElementById('micStatus').textContent = `Found ${d.results.length} book(s)`;
      }
    },
    error: function() {
      document.getElementById('micStatus').textContent = 'Search failed. Try again.';
    }
  });
}

function renderVoiceResults(books) {
  const grid = document.getElementById('voiceBooksGrid');
  const resultBox = document.getElementById('voiceResults');
  document.getElementById('resultCount').textContent = books.length + ' results';
  grid.innerHTML = '';

  if (!books.length) {
    grid.innerHTML = '<div class="empty-state col-span-4"><div class="empty-icon">📚</div><h5>No books found</h5><p>Try speaking more clearly or use a different language.</p></div>';
  } else {
    books.forEach(book => {
      const avail = book.copies_available > 0 ? 'available' : 'unavailable';
      const availText = book.copies_available > 0 ? `✅ ${book.copies_available} Available` : '❌ Borrowed';
      grid.innerHTML += `
        <div class="book-card">
          <a href="/books/detail/${book.id}" style="text-decoration:none;">
            <img src="${book.cover_url || ''}" alt="${book.title}" class="book-cover"
                 onerror="this.src='https://ui-avatars.com/api/?name=${encodeURIComponent(book.title.substring(0,2))}&background=1B2B4B&color=D4A853&size=300'"/>
            <div class="book-card-body">
              <div class="book-title">${book.title.substring(0, 55)}</div>
              <div class="book-author">${book.author || ''}</div>
              <span class="avail-badge badge-${avail}">${availText}</span>
            </div>
          </a>
        </div>`;
    });
  }

  resultBox.style.display = 'block';
  resultBox.scrollIntoView({ behavior: 'smooth', block: 'start' });
}
