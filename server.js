const express = require('express');
const multer = require('multer');
const fs = require('fs');
const path = require('path');
const app = express();

app.use(express.json());
app.use(express.urlencoded({ extended: true }));
app.use(express.static('rag-ui')); // your frontend folder

// Data folder
const DATA_DIR = path.join(__dirname, 'data');
if (!fs.existsSync(DATA_DIR)) fs.mkdirSync(DATA_DIR);

// Multer setup
const storage = multer.diskStorage({
  destination: (req, file, cb) => cb(null, DATA_DIR),
  filename: (req, file, cb) => cb(null, file.originalname) // keep original filename
});
const upload = multer({ storage });

// Upload files
app.post('/upload', upload.array('files'), (req, res) => {
  res.json({ status: 'ok' });
});

// Get list of files
app.get('/files', (req, res) => {
  const files = fs.readdirSync(DATA_DIR).map(file => {
    const stats = fs.statSync(path.join(DATA_DIR, file));
    return { name: file, size: stats.size };
  });
  res.json({ files });
});

// Delete file
app.post('/delete', (req, res) => {
  const { filename } = req.body;
  const filePath = path.join(DATA_DIR, filename);
  if (fs.existsSync(filePath)) {
    fs.unlinkSync(filePath);
    res.json({ status: 'deleted' });
  } else {
    res.status(404).json({ error: 'File not found' });
  }
});

// Serve files for viewing
app.get('/data/:filename', (req, res) => {
  const filePath = path.join(DATA_DIR, req.params.filename);
  if (fs.existsSync(filePath)) res.sendFile(filePath);
  else res.status(404).send('File not found');
});

// Start server
app.listen(3000, () => console.log('Server running on http://localhost:3000'));
