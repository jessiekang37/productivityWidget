//
//  EventCardView.swift
//  ProductivityWidget
//
//  Created by Jessie Kang on 12/14/26.
//
//reusable event card that displays the information (this does not modify the event)

import SwiftUI

struct EventCardView: View{
    let event: CalendarEvent?//uses regular let property rather than binding bc no modification
    
    var body: some View {
        VStack(alignment: .leading, spacing: 8){
            if let event = event{
                Text(event.title)
                    .font(.headline)
                HStack(spacing: 4){
                    Text(event.start,
                         format: .dateTime.hour().minute())
                    
                    if let eventEnd = event.end{ //eventEnd is initialized here to be = event.end (if not, it skips the block entirely)
                        Text("-") //if there is an event end (not all day), then we will first add a dash, then the end time
                        Text(
                            eventEnd,
                            format: .dateTime.hour().minute()
                        )
                    }
                }
                .font(.subheadline)
            } else {
                Text("No upcoming events")
                    .font(.subheadline)
            }
        }
        .padding(24)
        .frame(
            maxWidth: .infinity,
            alignment: .leading
        )
        .foregroundStyle(.white)
        .background(
            .blue,
            in: RoundedRectangle(cornerRadius: 14)
        )
    }
}
