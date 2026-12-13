//
//  CalendarEvent.swift
//  ProductivityWidget
//
//  Created by Jessie Kang on 12/13/26.
//

import Foundation

struct CalendarEvent: Identifiable {
    let id: String
    let title: String
    let start: Date
    let end: Date? //means event end date is optional (Date or nil)
    let isAllDay: Bool
}
