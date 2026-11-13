import { openDB, DBSchema, IDBPDatabase } from 'idb';

interface KrishiDB extends DBSchema {
  conversations: {
    key: string;
    value: {
      id: string;
      title: string;
      messages: any[];
      updated_at: string;
    };
  };
  queued_questions: {
    key: number;
    value: {
      id?: number;
      message: string;
      language: string;
      created_at: string;
    };
    indexes: { 'by-date': string };
  };
  cached_cache: {
    key: string;
    value: {
      key: string;
      data: any;
      cached_at: string;
    };
  };
}

const DB_NAME = 'krishi_mitra_offline_db';
const DB_VERSION = 1;

let dbPromise: Promise<IDBPDatabase<KrishiDB>> | null = null;

export function getDB() {
  if (!dbPromise) {
    dbPromise = openDB<KrishiDB>(DB_NAME, DB_VERSION, {
      upgrade(db) {
        if (!db.objectStoreNames.contains('conversations')) {
          db.createObjectStore('conversations', { keyPath: 'id' });
        }
        if (!db.objectStoreNames.contains('queued_questions')) {
          const qStore = db.createObjectStore('queued_questions', { keyPath: 'id', autoIncrement: true });
          qStore.createIndex('by-date', 'created_at');
        }
        if (!db.objectStoreNames.contains('cached_cache')) {
          db.createObjectStore('cached_cache', { keyPath: 'key' });
        }
      },
    });
  }
  return dbPromise;
}

export async function cacheData(key: string, data: any) {
  try {
    const db = await getDB();
    await db.put('cached_cache', {
      key,
      data,
      cached_at: new Date().toISOString(),
    });
  } catch (e) {
    console.error('Failed to cache data offline:', e);
  }
}

export async function getCachedData(key: string) {
  try {
    const db = await getDB();
    const entry = await db.get('cached_cache', key);
    return entry ? entry.data : null;
  } catch (e) {
    console.error('Failed to read cached data:', e);
    return null;
  }
}

export async function queueOfflineQuestion(message: string, language: string) {
  try {
    const db = await getDB();
    await db.add('queued_questions', {
      message,
      language,
      created_at: new Date().toISOString(),
    });
  } catch (e) {
    console.error('Failed to queue offline question:', e);
  }
}

export async function getQueuedQuestions() {
  try {
    const db = await getDB();
    return await db.getAll('queued_questions');
  } catch (e) {
    return [];
  }
}

export async function clearQueuedQuestion(id: number) {
  try {
    const db = await getDB();
    await db.delete('queued_questions', id);
  } catch (e) {
    console.error('Failed to clear queued question:', e);
  }
}
