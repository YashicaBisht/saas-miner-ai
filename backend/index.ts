import express from 'express';
import cors from 'cors';
import { PrismaClient } from '@prisma/client';
import { callAIModel } from './aiService';

const app = express();
const prisma = new PrismaClient();

app.use(cors());
app.use(express.json());

const PORT = process.env.PORT || 5000;

// Mock user endpoint
app.get('/api/me', async (req, res) => {
    try {
        const user = await prisma.user.findUnique({
            where: { email: 'mock@creatorverse.ai' },
            include: { creatorProfile: true }
        });
        res.json(user);
    } catch (error) {
        res.status(500).json({ error: 'Failed to fetch user' });
    }
});

// Dashboard Unified Endpoint
app.get('/api/dashboard', (req, res) => {
    res.json({
        creator: {
            name: "John Creator",
            followers: 48200,
            monthlyRevenue: 128000,
            engagementRate: 6.4,
            growthScore: 85
        },
        insight: {
            title: "AI Career Content",
            recommendation: "Consider launching a beginner-friendly course."
        },
        audience: [
            { name: "Students", value: 40 },
            { name: "Professionals", value: 35 },
            { name: "Buyers", value: 15 },
            { name: "Superfans", value: 10 }
        ],
        scenarios: [
            {
                title: "Launch AI Course",
                type: "Best Case",
                revenue: "₹2.1L",
                growth: 45,
                probability: 78
            },
            {
                title: "Focus on Sponsorships",
                type: "Expected Case",
                revenue: "₹1.3L",
                growth: 28,
                probability: 62
            },
            {
                title: "Start Newsletter",
                type: "Worst Case",
                revenue: "₹35K",
                growth: 12,
                probability: 35
            }
        ]
    });
});

// 1. Creator Brain
app.get('/api/creator/profile', async (req, res) => {
    try {
        const profile = await prisma.creatorProfile.findFirst();
        res.json(profile);
    } catch (error) {
        res.status(500).json({ error: 'Failed to fetch profile' });
    }
});

app.post('/api/creator/profile/generate', async (req, res) => {
    try {
        const { posts, model = 'gemini' } = req.body;
        const prompt = `Based on these posts, generate a creator profile with niche, contentStyle, expertise, personality, and audienceType. Return JSON. Posts: ${posts}`;
        const aiRes = await callAIModel(prompt, model);
        
        // Extract JSON from AI response (assuming it's formatted as markdown JSON)
        const jsonMatch = aiRes.match(/```json\n([\s\S]*)\n```/) || aiRes.match(/{[\s\S]*}/);
        const data = jsonMatch ? JSON.parse(jsonMatch[1] || jsonMatch[0]) : {};

        const profile = await prisma.creatorProfile.findFirst();
        if (profile) {
            const updated = await prisma.creatorProfile.update({
                where: { id: profile.id },
                data: {
                    niche: data.niche || profile.niche,
                    contentStyle: data.contentStyle || profile.contentStyle,
                    expertise: data.expertise || profile.expertise,
                    personality: data.personality || profile.personality,
                    audienceType: data.audienceType || profile.audienceType,
                }
            });
            res.json(updated);
        } else {
            res.status(404).json({ error: 'Profile not found' });
        }
    } catch (error) {
        res.status(500).json({ error: 'Failed to generate profile' });
    }
});

// 2. Audience Council
app.get('/api/audience/personas', async (req, res) => {
    try {
        const personas = await prisma.audiencePersona.findMany();
        res.json(personas.map(p => ({
            ...p,
            goals: JSON.parse(p.goals),
            painPoints: JSON.parse(p.painPoints)
        })));
    } catch (error) {
        res.status(500).json({ error: 'Failed to fetch personas' });
    }
});

// 3. Creator Multiverse
app.post('/api/multiverse/simulate', async (req, res) => {
    try {
        const { action, model = 'consensus' } = req.body;
        const prompt = `Simulate the outcome of a creator doing the following action: "${action}". 
        Provide Best Case, Expected Case, and Worst Case scenarios.
        For each, provide "Revenue" (e.g. ₹1.5L/month) and "Growth" (e.g. +40%).
        Return JSON with bestRevenue, bestGrowth, expectedRevenue, expectedGrowth, worstRevenue, worstGrowth.`;

        const aiRes = await callAIModel(prompt, model);
        
        const jsonMatch = aiRes.match(/```json\n([\s\S]*)\n```/) || aiRes.match(/{[\s\S]*}/);
        const data = jsonMatch ? JSON.parse(jsonMatch[1] || jsonMatch[0]) : {
            bestRevenue: '₹1.5L/month', bestGrowth: '+40%',
            expectedRevenue: '₹80k/month', expectedGrowth: '+20%',
            worstRevenue: '₹20k/month', worstGrowth: '+5%'
        };

        res.json({ action, ...data });
    } catch (error) {
        res.status(500).json({ error: 'Failed to simulate' });
    }
});

// 4. Opportunity Engine
app.get('/api/opportunities', async (req, res) => {
    try {
        const ops = await prisma.opportunity.findMany();
        res.json(ops);
    } catch (error) {
        res.status(500).json({ error: 'Failed to fetch opportunities' });
    }
});

// 5. Creator Oracle Chat
app.post('/api/oracle/chat', async (req, res) => {
    try {
        const { question, context, model = 'consensus' } = req.body;
        const prompt = `You are a strategic AI advisor for a creator.
        Context: ${JSON.stringify(context)}
        User Question: ${question}
        Provide a JSON response with: "recommendation" (string), "confidenceScore" (number 0-100), "projectedRevenue" (string), and "risks" (array of strings).`;

        const aiRes = await callAIModel(prompt, model);
        
        const jsonMatch = aiRes.match(/```json\n([\s\S]*)\n```/) || aiRes.match(/{[\s\S]*}/);
        const data = jsonMatch ? JSON.parse(jsonMatch[1] || jsonMatch[0]) : {
            recommendation: "Focus on building your core audience first before launching a paid course.",
            confidenceScore: 85,
            projectedRevenue: "₹50k/month initially",
            risks: ["Audience burnout", "High competition"]
        };

        res.json(data);
    } catch (error) {
        res.status(500).json({ error: 'Failed to chat with Oracle' });
    }
});

app.listen(PORT, () => {
    console.log(`Server running on port ${PORT}`);
});
