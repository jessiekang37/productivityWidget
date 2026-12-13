//
//  ContentView.swift
//  ProductivityWidget
//
//  Created by Jessie Kang on 12/13/26.
//

import SwiftUI

struct ContentView: View { //defines SwiftUI screen
    //mock tasks
    @State private var tasks: [TaskItem] = [ //State makes it into using changable data
        TaskItem(
            notionBlockID: "mock-1",
            title: "Learn Swift models",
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
            
            //Display the tasks - $creates bindings to each task where the button modifys the original task rather than a temp copy
            ForEach($tasks) { $task in
                Button{
                    task.toggleCompleted() //action when clicked
                }
                
                label: { //what the button looks like
                    HStack(spacing: 10){
                        Image(
                            systemName: task.isCompleted
                            ? "checkmark.circle.fill"
                            : "circle"
                        )
                        .foregroundStyle(
                            task.isCompleted ? .blue: .secondary
                        )
                        
                        Text(task.title)
                            .strikethrough(task.isCompleted)
                            .foregroundStyle(
                                task.isCompleted ? .secondary: .primary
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
            
            VStack(alignment: .leading, spacing: 8){
                Text(nextEvent.title)
                    .font(.headline)
                
                HStack(spacing: 4){
                    Text(
                        nextEvent.start,
                        format: .dateTime.hour().minute()
                    )
                    
                    if let eventEnd = nextEvent.end { //if there is an end time (so not all day)
                        Text("-")
                        
                        Text(
                            eventEnd,
                            format: .dateTime.hour().minute()
                        )
                    }
                }
                
                .font(.subheadline)
            }
            .padding(24) //adds space around edges of widget
            .frame(maxWidth: .infinity, alignment: .leading) //expand as wide as the parent permites; keeps contents aligned to left instead of center
            .foregroundStyle(.white) //makes card's foreground content white
            .background(
                .blue,
                in: RoundedRectangle(cornerRadius: 14)
            )
        }
        .padding(24)
        .frame(width:360, height: 480)
    }
}

#Preview { //renders view in Xcode without running the full app
    ContentView()
}
