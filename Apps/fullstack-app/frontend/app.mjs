import express from 'express';
import fetch from 'node-fetch';
import path from 'path';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const app = express();
const PORT = 3000;
const API_URL = process.env.API_URL || 'http://api:8000';

app.use(express.static('public'));
app.use(express.json());
app.use(express.urlencoded({ extended: true }));

app.get('/', (req, res) => {
    res.sendFile(path.join(__dirname, 'public', 'index.html'));
});

app.get('/api/times', async (req, res) => {
    try {
        const limit = req.query.limit || 50;
        const response = await fetch(`${API_URL}/times?limit=${limit}`);
        
        if (!response.ok) {
            throw new Error(`API responded with status ${response.status}`);
        }
        
        const data = await response.json();
        res.json(data);
    } catch (error) {
        console.error('Error fetching times:', error);
        res.status(500).json({ 
            error: 'Failed to fetch data from API',
            details: error.message 
        });
    }
});

app.get('/api/clients', async (req, res) => {
    try {
        const response = await fetch(`${API_URL}/clients`);
        
        if (!response.ok) {
            throw new Error(`API responded with status ${response.status}`);
        }
        
        const data = await response.json();
        res.json(data);
    } catch (error) {
        console.error('Error fetching clients:', error);
        res.status(500).json({ 
            error: 'Failed to fetch clients',
            details: error.message 
        });
    }
});

app.post('/api/time', async (req, res) => {
    try {
        const { client_name, action_type, details } = req.body;
        
        if (!client_name) {
            return res.status(400).json({ error: 'client_name is required' });
        }
        
        const response = await fetch(`${API_URL}/time`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                client_name: client_name,
                action_type: action_type || 'record',
                details: details || ''
            })
        });
        
        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.detail || `API responded with status ${response.status}`);
        }
        
        const data = await response.json();
        res.json(data);
    } catch (error) {
        console.error('Error posting time:', error);
        res.status(500).json({ 
            error: 'Failed to send data to API',
            details: error.message 
        });
    }
});

app.get('/health', async (req, res) => {
    try {
        const response = await fetch(`${API_URL}/health`);
        const apiData = await response.json();
        
        res.json({
            status: 'OK',
            service: 'frontend',
            backend: apiData,
            timestamp: new Date().toISOString(),
            api_url: API_URL
        });
    } catch (error) {
        res.status(500).json({ 
            status: 'ERROR', 
            service: 'frontend',
            error: 'Backend unavailable',
            details: error.message
        });
    }
});

app.use((err, req, res, next) => {
    console.error('Unhandled error:', err);
    res.status(500).json({ 
        error: 'Internal server error',
        details: process.env.NODE_ENV === 'development' ? err.message : 'Something went wrong'
    });
});

app.listen(PORT, '0.0.0.0', () => {
    console.log(`🚀 Frontend server running on http://0.0.0.0:${PORT}`);
    console.log(`🔗 API URL: ${API_URL}`);
    console.log(`📊 Health check: http://0.0.0.0:${PORT}/health`);
});