//
//  TaskRowView.swift
//  ProductivityWidget
//
//  Created by Jessie Kang on 12/14/26.
//
//reusable task-row interface 

import SwiftUI

struct TaskRowView: View {
    @Binding var task: TaskItem //binding will allow child view to modify state owned by parent - it means that TaskRowView reads and modifies the task that was passed through by ContentView, changing he og task in ContentView 

    var body: some View {
        Button {
            task.toggleCompleted()
        } label: {
            HStack(
                alignment: .top,
                spacing: 10,
                ) {
                Image(
                    systemName: task.isCompleted
                        ? "checkmark.circle.fill"
                        : "circle"
                )
                .padding(.leading, 2)
                .foregroundStyle(
                    task.isCompleted ? .blue : .secondary
                )

                Text(task.title)
                    .strikethrough(task.isCompleted)
                    .foregroundStyle(
                        task.isCompleted ? .secondary : .primary
                    )
                    .fixedSize(
                        horizontal: false, //respects parent's proposed size
                        vertical: true //uses text's ideal size
                    )

                Spacer()
            }
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .padding(
            .leading,
            CGFloat(task.indentLevel) * 16
        )
    }
}
