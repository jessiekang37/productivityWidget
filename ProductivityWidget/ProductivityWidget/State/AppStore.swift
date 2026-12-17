//
//  AppStore.swift
//  ProductivityWidget
//
//  Created by Jessie Kang on 12/17/26.
//
//This will own data and business calculations whereas Views focus on presentation and display

import Foundation // provides types such as Date
import Observation // provides types such as @Observable which lets SwiftUI detect changes to AppStore properties and refresh affected views

@Observable // allows SwiftUI to observe changes to instances of this class
final class AppStore {
    var tasks: [TaskItem]
    var nextEvent: CalendarEvent? //question mark makes it optional
    
    init(tasks: [TaskItem], nextEvent: CalendarEvent?){ //initializer
        self.tasks = tasks
        self.nextEvent = nextEvent
    }
    
    //syntax: since completedCount is computed from tasks, it needs to contain the calculation performed whenever the property is read
    var completedCount: Int {tasks.filter { task in task.isCompleted }.count}
        
        //$0 is Swift shorthand for first paramter passed into a closure (it rep each TaskItem being examined
    
    var completionProgress: Double {
        guard !tasks.isEmpty else {
            return 0
        }
        
        return Double(completedCount) / Double(tasks.count)
    }
    
    static func mock() -> AppStore{ //static function belongs to AppStore type itself, can call AppStore.mock() without first creating an instance
        let mockTasks = [
                TaskItem(
                    notionBlockID: "mock-1",
                    title: "Learn AppStore",
                    isCompleted: false,
                    indentLevel: 0
                )
            ]

            let mockEvent = CalendarEvent(
                id: "mock-event-1",
                title: "SwiftUI Study Session",
                start: Date.now.addingTimeInterval(60 * 60),
                end: Date.now.addingTimeInterval(2 * 60 * 60),
                isAllDay: false
            )

            return AppStore(
                tasks: mockTasks,
                nextEvent: mockEvent
            )
        
    }
        
}

    
    
    
    
