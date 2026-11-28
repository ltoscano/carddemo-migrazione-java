package dev.migration.messaging.contract;

/** MQ-ERR-DISPLAY layout (COACCT01.cbl:59-): message published on CARD.DEMO.ERROR by paragraph 9000-ERROR. Fields and PICs from the source. */
public record ErrorMessage(String mqErrorPara, String mqApplReturnMessage, int mqApplConditionCode, int mqApplReasonCode, String mqApplQueueName) {
    public String format() {
        String s = DisplayFormat.x(mqErrorPara, 25) + "  " + DisplayFormat.x(mqApplReturnMessage, 25) + "  "
                + DisplayFormat.n(mqApplConditionCode, 2) + "  " + DisplayFormat.n(mqApplReasonCode, 5) + "  " + DisplayFormat.x(mqApplQueueName, 48);
        return DisplayFormat.x(s, RequestMessage.LENGTH);
    }
}
