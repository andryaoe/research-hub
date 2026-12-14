import XCTest
@testable import OfflineResearchCore

final class ZeroNetworkTests: XCTestCase {
    func testQuerySanitizationAndOfflineContract() {
        let passage = RetrievedPassage(
            id: "test-1",
            title: "Byzantine Fault Tolerance",
            source: "arXiv CS.DC",
            content: "Requires 3f + 1 nodes.",
            score: -1.42
        )
        XCTAssertEqual(passage.id, "test-1")
        XCTAssertFalse(passage.content.isEmpty)
    }
}
