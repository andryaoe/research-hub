import SwiftUI
import OfflineResearchCore

final class OfflineURLProtocol: URLProtocol {
    override class func canInit(with request: URLRequest) -> Bool { true }
    override class func canonicalRequest(for request: URLRequest) -> URLRequest { request }
    override func startLoading() {
        let err = NSError(domain: "ZeroNetwork", code: -1009, userInfo: nil)
        client?.urlProtocol(self, didFailWithError: err)
    }
    override func stopLoading() {}
}

@main
struct OfflineResearchApp: App {
    init() { URLProtocol.registerClass(OfflineURLProtocol.self) }
    var body: some Scene {
        WindowGroup { ResearchHubView() }
    }
}

struct ResearchHubView: View {
    @State private var query = ""
    @State private var passages: [RetrievedPassage] = []
    @State private var status = "0% Network • SQLite FTS5 Ready"

    var body: some View {
        NavigationStack {
            VStack(spacing: 12) {
                HStack {
                    TextField("Ask anything offline...", text: $query)
                        .textFieldStyle(.roundedBorder)
                    Button("Ask") { runSearch() }
                        .buttonStyle(.borderedProminent)
                }
                Text(status).font(.caption).foregroundColor(.secondary)
                List(passages, id: \.id) { item in
                    VStack(alignment: .leading, spacing: 4) {
                        Text(item.title).font(.headline)
                        Text(item.content).font(.subheadline)
                        Text(item.source).font(.caption2).foregroundColor(.secondary)
                    }
                }
            }
            .padding()
            .navigationTitle("Research Hub")
        }
    }

    private func runSearch() {
        guard let dbPath = Bundle.main.path(forResource: "knowledge", ofType: "db"),
              let retriever = try? SQLiteFTSRetriever(databasePath: dbPath) else {
            status = "knowledge.db not found in bundle"
            return
        }
        passages = retriever.search(query: query, limit: 4)
        status = "Found \(passages.count) passages • 0 bytes network"
    }
}
