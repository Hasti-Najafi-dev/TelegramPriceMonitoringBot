class ChannelsData:

    def __init__(self):
        self.data = {}
        

    def add_channel(self, userID, channelID, status="off"):

        if userID not in self.data:
            self.data[userID] = []

        for channel in self.data[userID]:

            if channel["channelID"] == channelID:
                return False

        self.data[userID].append({
            "channelID": channelID,
            "status": status
        })

        return True


    def remove_channel(self, userID, channelID):

        if userID not in self.data:
            return False

        for channel in self.data[userID]:

            if channel["channelID"] == channelID:

                self.data[userID].remove(channel)

                if len(self.data[userID]) == 0:
                    del self.data[userID]

                return True

        return False


    def get_channels(self, userID):

        return self.data.get(userID, [])
    
    def get_status(self, userID, channelID):

        if userID not in self.data:
            return None

        for channel in self.data[userID]:

            if channel["channelID"] == channelID:
                return channel["status"]

        return None
    
    
    def status_on(self, userID, channelID):

        if userID not in self.data:
            return False

        for channel in self.data[userID]:

            if channel["channelID"] == channelID:

                channel["status"] = "on"
                

                return True

        return False
    
    def status_off(self, userID, channelID):

        if userID not in self.data:
            return False

        for channel in self.data[userID]:

            if channel["channelID"] == channelID:

                channel["status"] = "off"
                
                return True

        return False
    
    
    def get_sendable_channels(self):

        sendable_channels = []

        for user_channels in self.data.values():

            for channel in user_channels:

                if channel["status"] == "on":

                    sendable_channels.append(
                        channel["channelID"]
                    )

        return sendable_channels