import { GoogleGenAI } from '@google/genai';
import { OpenAI } from 'openai';
import axios from 'axios';
import dotenv from 'dotenv';

dotenv.config();

const geminiClient = process.env.GEMINI_API_KEY ? new GoogleGenAI({ apiKey: process.env.GEMINI_API_KEY }) : null;
const openaiClient = process.env.OPENAI_API_KEY ? new OpenAI({ apiKey: process.env.OPENAI_API_KEY }) : null;

type ModelType = 'gemini' | 'openai' | 'llama' | 'deepseek' | 'consensus';

export const callAIModel = async (prompt: string, model: ModelType = 'gemini'): Promise<string> => {
    switch (model) {
        case 'gemini':
            if (!geminiClient) throw new Error('Gemini API key missing');
            const response = await geminiClient.models.generateContent({
                model: 'gemini-3.5-flash',
                contents: prompt,
            });
            return response.text || '';
        
        case 'openai':
            if (!openaiClient) throw new Error('OpenAI API key missing');
            const openaiRes = await openaiClient.chat.completions.create({
                model: 'gpt-4o-mini',
                messages: [{ role: 'user', content: prompt }]
            });
            return openaiRes.choices[0].message.content || '';

        case 'llama':
        case 'deepseek':
            // Using OpenRouter for open source models as a default implementation
            if (!process.env.OPENROUTER_API_KEY) throw new Error('OpenRouter API key missing');
            const modelName = model === 'llama' ? 'meta-llama/llama-3-8b-instruct:free' : 'deepseek/deepseek-chat';
            const openRouterRes = await axios.post('https://openrouter.ai/api/v1/chat/completions', {
                model: modelName,
                messages: [{ role: 'user', content: prompt }]
            }, {
                headers: {
                    'Authorization': `Bearer ${process.env.OPENROUTER_API_KEY}`,
                    'HTTP-Referer': 'http://localhost:3000',
                }
            });
            return openRouterRes.data.choices[0].message.content;

        case 'consensus':
            // Combine responses from available models
            const promises = [];
            if (geminiClient) promises.push(callAIModel(prompt, 'gemini').catch(e => `Gemini Error: ${e.message}`));
            if (openaiClient) promises.push(callAIModel(prompt, 'openai').catch(e => `OpenAI Error: ${e.message}`));
            if (process.env.OPENROUTER_API_KEY) {
                promises.push(callAIModel(prompt, 'llama').catch(e => `Llama Error: ${e.message}`));
                promises.push(callAIModel(prompt, 'deepseek').catch(e => `DeepSeek Error: ${e.message}`));
            }

            const results = await Promise.all(promises);
            
            // Ask one model (Gemini or OpenAI) to synthesize the consensus
            const consensusPrompt = `
You are the AI Consensus Engine. Here are the responses from different AI models to the same prompt:

PROMPT: ${prompt}

RESPONSES:
${results.map((res, i) => `Model ${i+1}:\n${res}\n---`).join('\n')}

Synthesize the best, most comprehensive and accurate response combining the strengths of all these answers.
`;
            if (geminiClient) return callAIModel(consensusPrompt, 'gemini');
            if (openaiClient) return callAIModel(consensusPrompt, 'openai');
            return results.join('\n\n---\n\n');

        default:
            throw new Error(`Unsupported model: ${model}`);
    }
};
