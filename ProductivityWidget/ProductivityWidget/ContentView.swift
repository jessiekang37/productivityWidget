//
//  ContentView.swift
//  ProductivityWidget
//
//  Created by Jessie Kang on 12/13/26.
//

import SwiftUI

struct ContentView: View { //defines SwiftUI screen
    //mock tasks
    @State private var tasks: [TaskItem] = [ //State makes it into using changable data - it means that ContentView owns and manages the task array
        TaskItem(
            notionBlockID: "mock-1",
            title: "Review the architecture plan and write detailed notes about the next migration phase",
            isCompleted: false,
            indentLevel: 0
        ),
        
        TaskItem(
            notionBlockID: "mock-2",
            title: "Build the task interface",
            isCompleted: true,
            indentLevel: 0
            
        ),
        
        TaskItem(
            notionBlockID: "mock-3",
            title: "Add nested task support",
            isCompleted: false,
            indentLevel: 1
        )
    ]
    
    //mock cal event
    private let nextEvent = CalendarEvent(
        id: "mock-event-1",
        title: "SwiftUI Study Session",
        start: Date.now.addingTimeInterval(60 * 60), //60*60 means one hour from now
        end: Date.now.addingTimeInterval(2 * 60 * 60),
        isAllDay: false
    )
    
    //calculate completed tasks
    private var completedCount: Int {
        var count = 0
        
        for task in tasks{
            if task.isCompleted{
                count += 1
            }
        }
        
        return count
    }
    
    //for progress bar
    private var completionProgress: Double{
        if tasks.isEmpty{
            return 0
        }
        
        return Double(completedCount) / Double(tasks.count)
    }
    
    var body: some View { //body describes what Swift UI renders
        VStack(alignment: .leading, spacing: 16) { //VStack arranges elements vertically
            Text(
                Date.now,
                format: .dateTime
                    .weekday(.wide)
                    .month(.abbreviated)
                    .day()
            )
            .font(.title2.bold())
            
            Divider()
            
            Text("Today's tasks")
                .font(.headline)
            
            //Display the tasks in scrollable view- $creates bindings to each task where the button modifys the original task rather than a temp copy - using TaskRowView, we will create that binding
            TaskListView(tasks: $tasks)
                .frame(maxHeight: 160)
                
            
            //Display tasks + progress
            VStack(alignment: .leading, spacing: 6){
                Text(
                    "\(completedCount) of \(tasks.count) completed" //think of this like an f string in python
                )
                .font(.caption)
                .foregroundStyle(.secondary)
                
                ProgressView(value:completionProgress)
            }
            .padding(.top, 8) //padding for progress bar
            
            Spacer() //consumes unused space
            
            
            //display the event
            Text("Upcoming event")
                .font(.headline)
            
            //using our view to display the next event
            EventCardView(event: nextEvent)
            
        }
        .padding(24)
        .frame(width:360, height: 480)
    }
}

#Preview { //renders view in Xcode without running the full app
    ContentView()
}
