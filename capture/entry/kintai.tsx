import '../fake/fetch.js';
import React from 'react';
import { createRoot } from 'react-dom/client';
import App from '@kintai/app/page';
createRoot(document.getElementById('root')!).render(<App />);
