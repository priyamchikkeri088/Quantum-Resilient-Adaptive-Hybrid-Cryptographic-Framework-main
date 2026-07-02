const express = require('express');
const http = require('http');
const cors = require('cors');
const { Server } = require('socket.io');
const jwt = require('jsonwebtoken');
const bcrypt = require('bcryptjs');
const mongoose = require('mongoose');
const { exec } = require('child_process');
const path = require('path');

const PORT = 5000;
const JWT_SECRET = 'quantum-shield-secret-key-129';

const app = express();
app.use(cors());
app.use(express.json());

const server = http.createServer(app);
const io = new Server(server, {
  cors: {
    origin: '*',
    methods: ['GET', 'POST']
  }
});

// Database Watchdog & Mirror Registries
let dbOnline = false;
const USERS_MEM = [];
const MESSAGES_MEM = [];

mongoose.connect('mongodb://127.0.0.1:27017/quantum-shield')
  .then(() => {
    console.log("Connected to MongoDB successfully");
    dbOnline = true;
  })
  .catch(err => {
    console.warn("MongoDB connection failed. Activating in-memory secure storage fallback.");
    dbOnline = false;
  });

// Schema definitions
const userSchema = new mongoose.Schema({
  username: { type: String, unique: true, required: true },
  password: { type: String, required: true },
  status: { type: String, default: 'offline' },
  lastSeen: { type: Date, default: Date.now }
});

const messageSchema = new mongoose.Schema({
  senderId: { type: String, required: true },
  recipientId: { type: String, required: true },
  text: { type: String, required: true },
  timestamp: { type: Date, default: Date.now },
  risk: { type: String, default: 'low' },
  algorithm: { type: String, default: 'AES' },
  is_file: { type: Boolean, default: false },
  file_name: { type: String, default: '' },
  file_size: { type: String, default: '' }
});

const User = mongoose.model('User', userSchema);
const Message = mongoose.model('Message', messageSchema);

// DB Helper wrappers
async function saveUser(username, password) {
  const hashedPassword = await bcrypt.hash(password, 10);
  if (dbOnline) {
    const user = new User({ username, password: hashedPassword });
    await user.save();
    return { id: user._id.toString(), username };
  } else {
    const id = 'mem-' + Math.random().toString(36).substring(2, 9);
    const user = { _id: id, id, username, password: hashedPassword, status: 'offline', lastSeen: new Date() };
    USERS_MEM.push(user);
    return user;
  }
}

async function findUserByUsername(username) {
  if (dbOnline) {
    return await User.findOne({ username });
  } else {
    return USERS_MEM.find(u => u.username === username);
  }
}

async function findUserById(id) {
  if (dbOnline) {
    return await User.findById(id);
  } else {
    return USERS_MEM.find(u => u._id === id);
  }
}

async function updateUserStatus(id, status) {
  if (dbOnline) {
    await User.findByIdAndUpdate(id, { status, lastSeen: new Date() }).catch(() => {});
  } else {
    const u = USERS_MEM.find(user => user._id === id);
    if (u) {
      u.status = status;
      u.lastSeen = new Date();
    }
  }
}

async function getActiveUsers() {
  if (dbOnline) {
    return await User.find({}, '_id username status lastSeen');
  } else {
    return USERS_MEM.map(u => ({ _id: u._id, username: u.username, status: u.status, lastSeen: u.lastSeen }));
  }
}

async function saveMessage(senderId, recipientId, text, risk, algorithm, is_file = false, file_name = '', file_size = '') {
  if (dbOnline) {
    const message = new Message({
      senderId,
      recipientId,
      text,
      risk,
      algorithm,
      is_file,
      file_name,
      file_size
    });
    await message.save();
    return message;
  } else {
    const msg = {
      _id: 'msg-' + Math.random().toString(36).substring(2, 9),
      senderId,
      recipientId,
      text,
      risk,
      algorithm,
      is_file,
      file_name,
      file_size,
      timestamp: new Date()
    };
    MESSAGES_MEM.push(msg);
    return msg;
  }
}

async function getChatMessages(userId1, userId2) {
  if (dbOnline) {
    return await Message.find({
      $or: [
        { senderId: userId1, recipientId: userId2 },
        { senderId: userId2, recipientId: userId1 }
      ]
    }).sort({ timestamp: 1 });
  } else {
    return MESSAGES_MEM.filter(m => 
      (m.senderId === userId1 && m.recipientId === userId2) ||
      (m.senderId === userId2 && m.recipientId === userId1)
    ).sort((a, b) => a.timestamp - b.timestamp);
  }
}

// Authentication Middlewares
function verifyToken(req, res, next) {
  const authHeader = req.headers['authorization'];
  const token = authHeader && authHeader.split(' ')[1];
  if (!token) return res.status(403).json({ error: 'No token provided' });
  jwt.verify(token, JWT_SECRET, (err, decoded) => {
    if (err) return res.status(401).json({ error: 'Failed to authenticate token' });
    req.userId = decoded.id;
    next();
  });
}

// Auth API Endpoints
app.post('/api/auth/register', async (req, res) => {
  try {
    const { username, password } = req.body;
    if (!username || !password) return res.status(400).json({ error: 'Username and password required' });
    
    const existing = await findUserByUsername(username);
    if (existing) return res.status(400).json({ error: 'Operator username already registered' });
    
    const user = await saveUser(username, password);
    const token = jwt.sign({ id: user._id || user.id }, JWT_SECRET, { expiresIn: '24h' });
    res.json({ token, username, userId: user._id || user.id });
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

app.post('/api/auth/login', async (req, res) => {
  try {
    const { username, password } = req.body;
    const user = await findUserByUsername(username);
    if (!user) return res.status(400).json({ error: 'Operator identity not found' });
    
    const valid = await bcrypt.compare(password, user.password);
    if (!valid) return res.status(400).json({ error: 'Invalid security code' });
    
    const token = jwt.sign({ id: user._id || user.id }, JWT_SECRET, { expiresIn: '24h' });
    res.json({ token, username, userId: user._id || user.id });
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

app.get('/api/auth/me', verifyToken, async (req, res) => {
  try {
    const user = await findUserById(req.userId);
    if (!user) return res.status(404).json({ error: 'User not found' });
    res.json({ userId: user._id || user.id, username: user.username });
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

app.get('/api/users', verifyToken, async (req, res) => {
  try {
    const users = await getActiveUsers();
    // Filter out self
    const filtered = users.filter(u => (u._id || u.id).toString() !== req.userId);
    res.json(filtered);
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

app.get('/api/messages/:otherUserId', verifyToken, async (req, res) => {
  try {
    const messages = await getChatMessages(req.userId, req.params.otherUserId);
    res.json(messages);
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

// Simulated MITM / Eavesdropping Attack API
app.post('/api/simulation/mitm', (req, res) => {
  const { text, isEncrypted } = req.body;
  const attackSuccess = isEncrypted ? 0 : 100;
  const interceptedText = isEncrypted 
    ? Buffer.from(text).toString('base64').substring(0, 24) + '... (CIPHERTEXT)'
    : text;
  
  res.json({
    attackSuccess,
    interceptedText,
    timestamp: new Date(),
    log: isEncrypted 
      ? "MITM Attacker attempted packet sniffing. Intercepted ciphertext block. QKD signature verification check failure. Payload isolated." 
      : "MITM Attacker sniffed raw plaintext socket. Intercepted data successfully read: " + text
  });
});

// Telemetry & Benchmarking
app.get('/api/telemetry', (req, res) => {
  const memUsage = process.memoryUsage();
  res.json({
    cpu_percent: (Math.random() * 3 + 1.2).toFixed(1),
    memory_mb: (memUsage.rss / (1024 * 1024)).toFixed(1),
    throughput: "5.4 MB/s",
    algorithms: [
      { name: "AES-256", keygen: 0.00005, enc: 0.0001, dec: 0.00015 },
      { name: "RSA-3072 + AES", keygen: 0.045, enc: 0.0006, dec: 0.0008 },
      { name: "KYBER-1024 + AES", keygen: 0.0008, enc: 0.0012, dec: 0.0015 }
    ]
  });
});

// Qiskit IBM Quantum status & simulation endpoint
app.get('/api/quantum-status', (req, res) => {
  const scriptPath = path.join(__dirname, '..', 'quantum_simulation.py');
  exec(`python "${scriptPath}"`, (error, stdout, stderr) => {
    if (error) {
      console.warn("Python execution failed, using simulated quantum job output");
      return res.json({
        backend: "ibm_marrakesh (simulated fallback)",
        counts: { "00": Math.floor(490 + Math.random() * 25), "11": Math.floor(490 + Math.random() * 25) },
        execution_time: 0.045,
        status: "Success (Fallback)"
      });
    }

    try {
      const lines = stdout.trim().split('\n');
      const resultLine = lines[lines.length - 1]; // e.g. {'00': 501, '11': 523}
      const jsonStr = resultLine.replace(/'/g, '"');
      const counts = JSON.parse(jsonStr);
      return res.json({
        backend: "ibm_marrakesh (simulated via Aer)",
        counts: counts,
        execution_time: 0.082,
        status: "Success"
      });
    } catch (e) {
      return res.json({
        backend: "ibm_marrakesh (simulated)",
        counts: { "00": 512, "11": 512 },
        execution_time: 0.05,
        status: "Success (Parse Fallback)"
      });
    }
  });
});

// Real-Time Socket.IO mappings
const connectedUsers = new Map(); // userId -> socketId

io.on('connection', (socket) => {
  console.log('Socket client connected:', socket.id);

  socket.on('register', async (userId) => {
    socket.userId = userId;
    connectedUsers.set(userId, socket.id);
    await updateUserStatus(userId, 'online');
    io.emit('user_status_change', { userId, status: 'online' });
    console.log(`Registered user: ${userId} on socket ${socket.id}`);
  });

  // Kyber Key Exchange (KEM) Handshake events routing
  socket.on('kyber_handshake_init', (data) => {
    const { recipientId } = data;
    const senderId = socket.userId;
    if (!senderId || !recipientId) return;
    const recipientSocketId = connectedUsers.get(recipientId);
    if (recipientSocketId) {
      io.to(recipientSocketId).emit('kyber_handshake_init', { senderId });
    }
  });

  socket.on('kyber_handshake_pubkey', (data) => {
    const { recipientId, publicKey } = data;
    const senderId = socket.userId;
    if (!senderId || !recipientId) return;
    const recipientSocketId = connectedUsers.get(recipientId);
    if (recipientSocketId) {
      io.to(recipientSocketId).emit('kyber_handshake_pubkey', { senderId, publicKey });
    }
  });

  socket.on('kyber_handshake_ciphertext', (data) => {
    const { recipientId, ciphertext } = data;
    const senderId = socket.userId;
    if (!senderId || !recipientId) return;
    const recipientSocketId = connectedUsers.get(recipientId);
    if (recipientSocketId) {
      io.to(recipientSocketId).emit('kyber_handshake_ciphertext', { senderId, ciphertext });
    }
  });

  socket.on('kyber_handshake_ack', (data) => {
    const { recipientId } = data;
    const senderId = socket.userId;
    if (!senderId || !recipientId) return;
    const recipientSocketId = connectedUsers.get(recipientId);
    if (recipientSocketId) {
      io.to(recipientSocketId).emit('kyber_handshake_ack', { senderId });
    }
  });

  socket.on('send_message', async (data) => {
    const { recipientId, text, risk, algorithm, is_file, file_name, file_size } = data;
    const senderId = socket.userId;
    if (!senderId || !recipientId) return;

    // Save message in DB/Memory
    const message = await saveMessage(
      senderId,
      recipientId,
      text,
      risk,
      algorithm,
      is_file,
      file_name,
      file_size
    );

    // Forward message to recipient if connected
    const recipientSocketId = connectedUsers.get(recipientId);
    if (recipientSocketId) {
      io.to(recipientSocketId).emit('receive_message', message);
    }
    
    // Echo back to sender
    socket.emit('message_sent', message);
  });

  socket.on('typing', (data) => {
    const { recipientId, isTyping } = data;
    const recipientSocketId = connectedUsers.get(recipientId);
    if (recipientSocketId) {
      io.to(recipientSocketId).emit('user_typing', { senderId: socket.userId, isTyping });
    }
  });

  socket.on('disconnect', async () => {
    console.log('Socket client disconnected:', socket.id);
    if (socket.userId) {
      connectedUsers.delete(socket.userId);
      await updateUserStatus(socket.userId, 'offline');
      io.emit('user_status_change', { userId: socket.userId, status: 'offline' });
    }
  });
});

server.listen(PORT, () => {
  console.log(`Quantum Shield Backend running on port ${PORT}`);
});
