//
//  ContentView.swift
//  ProductivityWidget
//
//  Created by Jessie Kang on 12/13/26.
//
// ContentView's purpose is describing the interface - how the data is displayed 

import SwiftUI

struct ContentView: View { //defines SwiftUI screen
    
    @State private var store = AppStore.mock() //preserves AppStore instance throughout ContentView's lifecycle
    
    var body: some View { //body describes what Swift UI renders
        @Bindable var bindableStore = store //creates edtiable wrapper around same observable AppStore instance enables the Binding<[TaskItem]> required by TaskListView
        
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
            TaskListView(tasks: $bindableStore.tasks) //bindableStore is an alias to AppStore instance (thus to pull the tasks from it..)
                .frame(maxHeight: 160)
            
            
            //Display tasks + progress
            VStack(alignment: .leading, spacing: 6){
                Text(
                    "\(store.completedCount) of \(store.tasks.count) completed") //think of this like an f string in python
                .font(.caption)
                .foregroundStyle(.secondary)
                
                ProgressView(value:store.completionProgress)
            }
            .padding(.top, 8) //padding for progress bar
            
            Spacer() //consumes unused space
            
            
            //display the event
            Text("Upcoming event")
                .font(.headline)
            
            EventCardView(event: store.nextEvent)
        }
        
        .padding(24)
        .frame(width:360, height: 480)
    }
    
}

#Preview { //renders view in Xcode without running the full app
    ContentView()
}
