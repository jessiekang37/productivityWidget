//
//  TaskListView.swift
//  ProductivityWidget
//
//  Created by Jessie Kang on 12/14/26.
//
// now that we have a view for each row, we can make the scrollable view

import SwiftUI

struct TaskListView: View{
    @Binding var tasks: [TaskItem]
    
    var body: some View{
        if tasks.isEmpty {
            VStack(spacing: 8){
                Image(systemName: "checkmark.circle") //add circle with checkmark inside for vibes
                    . font(.title2)
                Text("All caught up!")
                    .font(.subheadline)
                
            }
            .foregroundStyle(.secondary)
            .frame(
                maxWidth: .infinity,
                maxHeight: .infinity
            )
        } else {
            ScrollView{
                LazyVStack(
                    alignment: .leading,
                    spacing: 12
                ){
                    ForEach($tasks){$task in
                        TaskRowView(task: $task)
                    }
                }
            }
        }
    }
}
