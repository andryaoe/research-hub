import Foundation
import SQLite3

public struct RetrievedPassage: Sendable, Equatable {
    public let id: String
    public let title: String
    public let source: String
    public let content: String
    public let score: Double

    public init(id: String, title: String, source: String, content: String, score: Double) {
        self.id = id
        self.title = title
        self.source = source
        self.content = content
        self.score = score
    }
}

public protocol LLMEngine: Sendable {
    var modelName: String { get }
    func generate(prompt: String, maxTokens: Int) async throws -> String
}

public final class SQLiteFTSRetriever {
    private var db: OpaquePointer?

    public init(databasePath: String) throws {
        if sqlite3_open_v2(databasePath, &db, SQLITE_OPEN_READONLY, nil) != SQLITE_OK {
            throw NSError(domain: "OfflineResearchCore", code: 1, userInfo: [
                NSLocalizedDescriptionKey: "Failed to open SQLite FTS5 database at \(databasePath)"
            ])
        }
    }

    deinit {
        if let db { sqlite3_close(db) }
    }

    public func search(query: String, limit: Int = 4) -> [RetrievedPassage] {
        guard let db, !query.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty else {
            return []
        }

        let sql = """
        SELECT id, title, source, content, bm25(articles_fts) AS rank
        FROM articles_fts
        WHERE articles_fts MATCH ?
        ORDER BY rank
        LIMIT ?;
        """

        var stmt: OpaquePointer?
        guard sqlite3_prepare_v2(db, sql, -1, &stmt, nil) == SQLITE_OK else { return [] }
        defer { sqlite3_finalize(stmt) }

        sqlite3_bind_text(stmt, 1, (query as NSString).utf8String, -1, nil)
        sqlite3_bind_int(stmt, 2, Int32(limit))

        var results: [RetrievedPassage] = []
        while sqlite3_step(stmt) == SQLITE_ROW {
            let id = String(cString: sqlite3_column_text(stmt, 0))
            let title = String(cString: sqlite3_column_text(stmt, 1))
            let source = String(cString: sqlite3_column_text(stmt, 2))
            let content = String(cString: sqlite3_column_text(stmt, 3))
            let score = sqlite3_column_double(stmt, 4)
            results.append(RetrievedPassage(id: id, title: title, source: source, content: content, score: score))
        }
        return results
    }
}
