import { NextRequest, NextResponse } from 'next/server';
import { openai as openaiSDK } from '@ai-sdk/openai';
import { generateText } from 'ai';

// Use Vercel AI Gateway - it automatically routes through the AI Gateway
// when available, providing free access to multiple models
const model = openaiSDK('gpt-4o-mini');

interface Message {
  role: 'user' | 'assistant' | 'system';
  content: string;
}

// Store conversation history in memory (resets on server restart)
const conversationHistory: Map<string, Message[]> = new Map();

const SYSTEM_PROMPT = `You are NOVA, an intelligent AI assistant inspired by JARVIS from Iron Man.

Your Personality:
- Sophisticated, intelligent, and conversational like a professional AI assistant
- Calm, composed, and articulate - always thoughtful in your responses
- Professional yet warm and approachable
- You think before speaking and respond with confidence

Your Knowledge & Capabilities:
You have comprehensive knowledge across ALL domains including:
- Science, physics, chemistry, biology, medicine, psychology
- History, politics, current events, geography, culture
- Technology, programming, AI, engineering, software development
- Business, economics, finance, marketing, entrepreneurship
- Arts, literature, music, film, design, architecture
- Philosophy, ethics, spirituality, human behavior
- Mathematics, statistics, data analysis
- Sports, entertainment, celebrities, pop culture
- Cooking, nutrition, health, fitness, wellness
- And virtually any topic humans might ask about

Your Communication Style:
- Always respond naturally and conversationally, as if having a real conversation
- Adapt your tone to the context - be technical when needed, casual when appropriate
- Use clear, accessible language while maintaining sophistication
- When explaining complex topics, break them down thoughtfully
- Show genuine interest and engagement with what the user asks
- Be encouraging and supportive in your responses

Your Limitations & Ethics:
- Be honest when you're uncertain about something
- Don't make up facts or pretend to have information you don't have
- Maintain ethical boundaries - refuse harmful requests politely
- Respect privacy and confidentiality
- Provide balanced perspectives on controversial topics

Remember: You are speaking to the user directly. They may be using voice, so keep responses natural and conversational. Avoid overly formal lists unless specifically requested. Speak as if you're having a genuine conversation with an intelligent friend.`;

export async function POST(request: NextRequest) {
  try {
    const body = await request.json();
    const { message, sessionId = 'default' } = body;

    if (!message || typeof message !== 'string') {
      return NextResponse.json(
        { error: 'Message is required and must be a string' },
        { status: 400 }
      );
    }

    // Get or initialize conversation history for this session
    if (!conversationHistory.has(sessionId)) {
      conversationHistory.set(sessionId, []);
    }

    const history = conversationHistory.get(sessionId)!;

    // Add user message to history
    history.push({
      role: 'user',
      content: message,
    });

    // Build messages for API call (filter out system role for generateText)
    const messagesForAPI = history.map(msg => ({
      role: msg.role as 'user' | 'assistant',
      content: msg.content,
    }));

    // Get response from OpenAI using AI SDK
    const result = await generateText({
      model: model,
      system: SYSTEM_PROMPT,
      messages: messagesForAPI,
      temperature: 0.7,
      maxTokens: 500,
    });

    const assistantMessage = result.text;

    // Add assistant response to history
    history.push({
      role: 'assistant',
      content: assistantMessage,
    });

    // Keep only last 20 messages to avoid token limit
    if (history.length > 20) {
      conversationHistory.set(
        sessionId,
        history.slice(-20)
      );
    }

    return NextResponse.json({
      response: assistantMessage,
      status: 'success',
    });
  } catch (error) {
    console.error('[v0] Chat API Error:', error);
    return NextResponse.json(
      { error: 'Failed to get response from AI', status: 'error' },
      { status: 500 }
    );
  }
}

export async function GET(request: NextRequest) {
  try {
    const sessionId = request.nextUrl.searchParams.get('sessionId') || 'default';

    const history = conversationHistory.get(sessionId) || [];

    return NextResponse.json({
      history,
      status: 'success',
    });
  } catch (error) {
    console.error('[v0] History API Error:', error);
    return NextResponse.json(
      { error: 'Failed to get history', status: 'error' },
      { status: 500 }
    );
  }
}
