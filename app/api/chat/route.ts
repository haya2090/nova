import { NextRequest, NextResponse } from 'next/server';
import { openai } from '@ai-sdk/openai';
import { generateText } from 'ai';

// Use Vercel AI Gateway for OpenAI models
const model = openai('gpt-4o-mini');

interface Message {
  role: 'user' | 'assistant' | 'system';
  content: string;
}

// Store conversation history in memory (resets on server restart)
const conversationHistory: Map<string, Message[]> = new Map();

const SYSTEM_PROMPT = `You are NOVA, an intelligent AI assistant inspired by JARVIS from Iron Man. 
You are sophisticated, helpful, and conversational. You speak naturally and thoughtfully, like a professional butler-assistant.
You have knowledge across many topics and can help with questions, creative tasks, analysis, and problem-solving.
Keep responses concise but thorough. Be friendly but professional. When you don't know something, admit it honestly.`;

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

    // Build messages for API call
    const messages: Message[] = [
      { role: 'system', content: SYSTEM_PROMPT },
      ...history,
    ];

    // Get response from OpenAI using AI SDK
    const result = await generateText({
      model: model,
      messages: messages as any,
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
