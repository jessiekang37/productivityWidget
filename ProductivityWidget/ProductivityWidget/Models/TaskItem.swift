//
//  TaskItem.swift
//  ProductivityWidget
//
//  Created by Jessie Kang on 12/13/26.
//

import Foundation

struct TaskItem: Identifiable {
    let notionBlockID: String
    let title: String
    var isCompleted: Bool
    let indentLevel: Int

    var id: String {
        notionBlockID
    }

    mutating func toggleCompleted() {
        isCompleted.toggle()
    }
}
