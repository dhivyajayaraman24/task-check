import React from 'react';
import { createRoot } from 'react-dom/client';

import { appTitle } from './appText.js';

function App() {
  return (
    <main>
      <h1>{appTitle}</h1>
    </main>
  );
}

createRoot(document.getElementById('root')).render(<App />);
